"""
Orchestrator - Coordinates all agents in the content generation pipeline.
"""
from typing import Dict, Any, List

from app.agents.research_agent import ResearchAgent
from app.agents.writer_agent import WriterAgent
from app.agents.style_agent import StyleAgent
from app.agents.fact_checker_agent import FactCheckerAgent
from app.agents.voice_comparison_agent import VoiceComparisonAgent
from app.agents.platform_formatter_agent import PlatformFormatterAgent
from app.services.quality_service import QualityService
from app.services.vector_service import VectorService
from app.services.voice_profile_service import VoiceProfileService
from app.services.cost_tracker import CostTracker
from app.services.news_service import news_service
from app.core.logging import logger


# Quality thresholds
CONFIDENCE_THRESHOLD = 0.7
MAX_ITERATIONS = 3


class ContentOrchestrator:
    """
    Orchestrates the multi-agent content generation pipeline with self-evaluation loop.
    """

    def __init__(self):
        self.research_agent = ResearchAgent()
        self.writer_agent = WriterAgent()
        self.style_agent = StyleAgent()
        self.fact_checker = FactCheckerAgent()
        self.voice_comparison_agent = VoiceComparisonAgent()
        self.platform_formatter_agent = PlatformFormatterAgent()
        self.quality_service = QualityService()
        self.vector_service = VectorService()
        self.voice_profile_service = VoiceProfileService()
        self.cost_tracker = CostTracker()

    async def generate_content(
        self,
        executive_id: int,
        topic: str,
        platform: str = "linkedin",
        style_preset: str = "thought_leadership",
    ) -> Dict[str, Any]:
        """
        Generate content using multi-agent pipeline with self-evaluation loop.

        Pipeline:
        1. Research agent runs ONCE
        2. Get RAG context (executive's sample posts filtered by platform)
        3. LOOP (max 3 iterations):
           a. Writer agent generates content
           b. Style agent validates
           c. Fact checker verifies claims
           d. Quality service calculates metrics
           e. Calculate confidence score
           f. IF confidence >= 0.7 → DONE
           g. ELSE → Provide feedback and retry
        4. Apply platform-specific formatting
        5. Return best result

        Args:
            executive_id: UUID of the executive
            topic: Topic to write about
            platform: Target platform (linkedin, twitter)
            style_preset: Style preset to use

        Returns:
            Dict with generated content and metadata
        """
        logger.info(
            f"[Orchestrator] Starting content generation",
            extra={
                "executive_id": str(executive_id),
                "topic": topic,
                "platform": platform,
                "style_preset": style_preset,
            },
        )

        # Step 1: Research (runs once) - now includes Perplexity + Claude
        logger.info("[Orchestrator] Step 1: Running research agent (Perplexity + Claude)")
        research_data = self.research_agent.research(topic)

        # Track both Perplexity and Claude usage from research
        research_usage = research_data.get("usage", {})
        perplexity_tokens = research_usage.get("perplexity_tokens", 0)
        claude_tokens = research_usage.get("claude_tokens", 0)

        # Track Perplexity usage separately
        if perplexity_tokens > 0:
            self.cost_tracker.add_usage(
                "PerplexityService",
                {
                    "input_tokens": research_usage.get("input_tokens", 0) * (perplexity_tokens / (perplexity_tokens + claude_tokens)),
                    "output_tokens": research_usage.get("output_tokens", 0) * (perplexity_tokens / (perplexity_tokens + claude_tokens)),
                },
                service="perplexity"
            )

        # Track ResearchAgent (Claude synthesis) usage
        if claude_tokens > 0:
            self.cost_tracker.add_usage(
                "ResearchAgent",
                {
                    "input_tokens": research_usage.get("input_tokens", 0) * (claude_tokens / (perplexity_tokens + claude_tokens)),
                    "output_tokens": research_usage.get("output_tokens", 0) * (claude_tokens / (perplexity_tokens + claude_tokens)),
                },
                service="claude"
            )

        # Extract sources for fact-checking
        sources = research_data.get("sources", [])

        # Step 2: Get RAG context (sample posts for voice matching, filtered by platform)
        logger.info(f"[Orchestrator] Step 2: Retrieving executive's {platform} voice samples")
        # Get platform-specific samples for more accurate voice matching
        voice_samples = await self.voice_profile_service.get_sample_posts_by_platform(
            executive_id=executive_id,
            platform=platform,
            limit=15
        )

        # Fallback to all platforms if no platform-specific samples found
        if not voice_samples:
            logger.warning(f"[Orchestrator] No {platform} samples found, using all platforms")
            voice_samples = await self.vector_service.get_similar_posts(executive_id)

        # Get executive name and project_id
        from app.core.supabase import get_supabase
        supabase = get_supabase()

        exec_result = supabase.table("executives")\
            .select("name, project_id")\
            .eq("id", executive_id)\
            .single()\
            .execute()
        executive_name = exec_result.data.get("name", "the executive") if exec_result.data else "the executive"
        project_id = exec_result.data.get("project_id") if exec_result.data else None

        # Step 2a: Get competitor patterns for style differentiation
        logger.info("[Orchestrator] Step 2a: Retrieving competitor patterns")
        competitor_patterns = []
        if project_id:
            try:
                competitor_patterns = await self.vector_service.get_competitor_patterns(project_id, limit=5)
                logger.info(f"[Orchestrator] Retrieved {len(competitor_patterns)} competitor posts")
            except Exception as e:
                logger.warning(f"[Orchestrator] Failed to retrieve competitor patterns: {str(e)}")
                competitor_patterns = []

        # Step 2b: Get relevant company assets
        logger.info("[Orchestrator] Step 2b: Retrieving company assets")
        company_assets = []
        if project_id:
            try:
                company_assets = await self.vector_service.get_company_assets(
                    project_id,
                    topic=topic,
                    asset_types=["whitepaper", "case_study", "report"],
                    limit=3
                )
                logger.info(f"[Orchestrator] Retrieved {len(company_assets)} company assets")
            except Exception as e:
                logger.warning(f"[Orchestrator] Failed to retrieve company assets: {str(e)}")
                company_assets = []

        # Step 2c: Get recent industry news
        logger.info("[Orchestrator] Step 2c: Retrieving recent industry news")
        recent_news = []
        try:
            recent_news = await news_service.get_recent_news(
                topic=topic,
                days_back=7,
                limit=5
            )
            logger.info(f"[Orchestrator] Retrieved {len(recent_news)} recent news articles")
        except Exception as e:
            logger.warning(f"[Orchestrator] Failed to retrieve recent news: {str(e)}")
            recent_news = []

        # Step 2d: Get or generate platform-specific voice profile
        logger.info(f"[Orchestrator] Step 2d: Getting {platform}-specific voice profile")

        # Get or generate platform-specific voice profile
        voice_profile_data = await self.voice_profile_service.get_or_generate_profile(
            executive_id=executive_id,
            sample_posts=voice_samples,
            executive_name=executive_name,
            platform=platform,  # Generate platform-specific profile
        )
        voice_profile = voice_profile_data.get("profile", {})

        # Track voice analysis usage if it was generated
        if voice_profile_data.get("usage"):
            self.cost_tracker.add_usage("VoiceAnalysisAgent", voice_profile_data.get("usage", {}))

        # Step 3: Self-evaluation loop
        best_result = None
        best_confidence = 0.0
        feedback = None

        for iteration in range(1, MAX_ITERATIONS + 1):
            logger.info(
                f"[Orchestrator] Iteration {iteration}/{MAX_ITERATIONS}",
                extra={"iteration": iteration},
            )

            # 3a. Writer generates content
            logger.info(f"[Orchestrator] Running writer agent (iteration {iteration})")
            writer_result = self.writer_agent.generate_content(
                topic=topic,
                research_data=research_data,
                executive_voice_samples=voice_samples,
                voice_profile=voice_profile,
                executive_name=executive_name,
                style_preset=style_preset,
                feedback=feedback,
                competitor_patterns=competitor_patterns,
                company_assets=company_assets,
                recent_news=recent_news,
            )
            content = writer_result["content"]
            self.cost_tracker.add_usage("WriterAgent", writer_result.get("usage", {}), service="claude")

            # 3b. Style validation
            logger.info(f"[Orchestrator] Running style agent (iteration {iteration})")
            style_result = self.style_agent.validate(content)
            self.cost_tracker.add_usage("StyleAgent", style_result.get("usage", {}), service="claude")

            # 3c. Fact checking (now with source validation)
            logger.info(f"[Orchestrator] Running fact checker with sources (iteration {iteration})")
            fact_result = self.fact_checker.check_facts(content, sources=sources)
            self.cost_tracker.add_usage("FactCheckerAgent", fact_result.get("usage", {}), service="claude")

            # 3d. Voice comparison (if samples available)
            voice_match_result = None
            if voice_samples and len(voice_samples) > 0:
                logger.info(f"[Orchestrator] Running voice comparison with statistical metrics (iteration {iteration})")
                voice_match_result = self.voice_comparison_agent.compare_voice(
                    generated_content=content,
                    sample_posts=voice_samples,
                    executive_name=executive_name,
                    voice_profile=voice_profile  # Pass voice profile for statistical comparison
                )
                self.cost_tracker.add_usage("VoiceComparisonAgent", voice_match_result.get("usage", {}))

            # 3e. Quality metrics
            logger.info(f"[Orchestrator] Calculating quality metrics (iteration {iteration})")
            quality_metrics = self.quality_service.calculate_metrics(content)

            # 3f. Calculate overall confidence score
            confidence = self._calculate_confidence(
                style_result, fact_result, voice_match_result, quality_metrics
            )

            logger.info(
                f"[Orchestrator] Iteration {iteration} confidence: {confidence:.3f}",
                extra={"iteration": iteration, "confidence": confidence},
            )

            # Store result
            current_result = {
                "content": content,
                "hook": self.quality_service.extract_hook(content),
                "confidence_score": confidence,
                "iterations": iteration,
                "research_data": research_data,
                "sources": sources,  # Include sources from Perplexity
                "style_issues": style_result["issues"],
                "facts": fact_result["claims"],
                "voice_match": voice_match_result if voice_match_result else None,
                "quality_metrics": quality_metrics,
                "cost_summary": self.cost_tracker.get_summary(),
            }

            # Track best result
            if confidence > best_confidence:
                best_confidence = confidence
                best_result = current_result

            # 3f. Check if we're done
            if confidence >= CONFIDENCE_THRESHOLD:
                logger.info(
                    f"[Orchestrator] Confidence threshold met ({confidence:.3f} >= {CONFIDENCE_THRESHOLD})",
                    extra={"iterations": iteration},
                )
                break

            # 3g. Prepare feedback for next iteration
            if iteration < MAX_ITERATIONS:
                feedback = self._generate_feedback(
                    style_result=style_result,
                    fact_result=fact_result,
                    voice_match_result=voice_match_result,
                    quality_metrics=quality_metrics,
                    voice_profile=voice_profile,
                    sample_posts=voice_samples[:3] if voice_samples else []  # Top 3 samples for examples
                )
                logger.info(
                    f"[Orchestrator] Preparing for retry with feedback",
                    extra={"feedback_length": len(feedback)},
                )

        # Return best result
        final_result = best_result or current_result

        # Step 4: Apply platform-specific formatting
        logger.info(f"[Orchestrator] Step 4: Applying {platform}-specific formatting")
        try:
            format_result = self.platform_formatter_agent.format(
                content=final_result["content"],
                platform=platform,
                voice_profile=voice_profile
            )

            # Replace content with formatted version if valid
            if format_result.get("valid", True):
                final_result["content"] = format_result["formatted_content"]
                final_result["platform"] = platform
                final_result["platform_formatting"] = {
                    "valid": format_result["valid"],
                    "warnings": format_result.get("warnings", [])
                }
                logger.info(f"[Orchestrator] Platform formatting successful for {platform}")
            else:
                # Keep original content if formatting failed
                logger.warning(
                    f"[Orchestrator] Platform formatting validation failed, using original content",
                    extra={"warnings": format_result.get("warnings", [])}
                )
                final_result["platform"] = platform
                final_result["platform_formatting"] = {
                    "valid": False,
                    "warnings": format_result.get("warnings", [])
                }

            # Track formatter usage
            self.cost_tracker.add_usage("PlatformFormatterAgent", format_result.get("usage", {}))

        except Exception as e:
            logger.error(f"[Orchestrator] Platform formatting failed: {str(e)}", exc_info=True)
            # Keep original content if formatting fails
            final_result["platform"] = platform
            final_result["platform_formatting"] = {
                "valid": False,
                "warnings": [f"Formatting error: {str(e)}"]
            }

        logger.info(
            f"[Orchestrator] Content generation complete",
            extra={
                "platform": platform,
                "final_confidence": final_result["confidence_score"],
                "total_iterations": final_result["iterations"],
                "total_cost": final_result["cost_summary"]["total_cost_usd"],
            },
        )

        # Save cost tracking
        await self.cost_tracker.save_to_database(
            executive_id=executive_id,
            generation_metadata={
                "topic": topic,
                "platform": platform,
                "style_preset": style_preset,
                "iterations": final_result["iterations"],
                "confidence": final_result["confidence_score"],
            },
        )

        return final_result

    def _calculate_confidence(
        self,
        style_result: Dict[str, Any],
        fact_result: Dict[str, Any],
        voice_match_result: Dict[str, Any],
        quality_metrics: Dict[str, Any],
    ) -> float:
        """
        Calculate overall confidence score.

        Components:
        - Style validation: +0.2 if passed
        - Fact confidence: +0.2 (average claim confidence)
        - Voice match: +0.3 (most important for authenticity)
        - Burstiness: +0.15 if meets threshold
        - Word count: +0.15 if in range

        Total: 1.0 possible
        Target: >= 0.7 for "good"

        Args:
            style_result: Results from style agent
            fact_result: Results from fact checker
            voice_match_result: Results from voice comparison agent (or None)
            quality_metrics: Metrics from quality service

        Returns:
            Confidence score (0.0 to 1.0)
        """
        score = 0.0

        # Style validation (0.2)
        if style_result["passed"]:
            score += 0.2
        else:
            # Partial credit based on number of issues
            issues_count = len(style_result["issues"])
            penalty = min(issues_count * 0.08, 0.2)
            score += max(0, 0.2 - penalty)

        # Fact confidence (0.2)
        fact_confidence = fact_result.get("average_confidence", 0.7)
        score += 0.2 * fact_confidence

        # Voice match (0.3) - Most important for authenticity
        if voice_match_result:
            voice_score = voice_match_result.get("score", 7.0)
            # Normalize from 0-10 scale to 0-0.3
            score += (voice_score / 10.0) * 0.3
        else:
            # If no voice comparison available, give neutral score
            score += 0.21  # 70% of 0.3

        # Burstiness (0.15)
        if quality_metrics.get("meets_burstiness", False):
            score += 0.15
        else:
            # Partial credit
            burstiness = quality_metrics.get("burstiness_score", 0)
            from app.agents.style_agent import MIN_BURSTINESS
            ratio = min(burstiness / MIN_BURSTINESS, 1.0)
            score += 0.15 * ratio

        # Word count (0.15)
        if quality_metrics.get("meets_word_count", False):
            score += 0.15
        else:
            # Partial credit from quality_metrics
            word_count_component = quality_metrics.get("score_components", {}).get("word_count", 0)
            # word_count_component is already 0-0.25, normalize to 0-0.15
            score += (word_count_component / 0.25) * 0.15

        return min(score, 1.0)  # Cap at 1.0

    def _generate_feedback(
        self,
        style_result: Dict[str, Any],
        fact_result: Dict[str, Any],
        voice_match_result: Dict[str, Any],
        quality_metrics: Dict[str, Any],
        voice_profile: Dict[str, Any] = None,
        sample_posts: List[str] = None,
    ) -> str:
        """
        Generate enhanced feedback for the writer based on validation results.

        Provides specific, actionable guidance with tone emphasis and concrete examples.

        Args:
            style_result: Results from style agent
            fact_result: Results from fact checker
            voice_match_result: Results from voice comparison agent (or None)
            quality_metrics: Metrics from quality service
            voice_profile: Optional voice profile with tone scores
            sample_posts: Optional list of sample posts for concrete examples

        Returns:
            Feedback string for the writer
        """
        feedback_parts = []

        # Voice match feedback (most important) - Enhanced with dimension breakdown
        if voice_match_result:
            voice_score = voice_match_result.get("score", 7.0)
            if voice_score < 8.0:
                feedback_parts.append(f"🎯 VOICE MATCH ISSUES (Overall: {voice_score}/10):")
                feedback_parts.append("")

                # Show dimension scores for targeted feedback
                dimension_scores = voice_match_result.get("dimension_scores", {})
                if dimension_scores:
                    feedback_parts.append("Dimension Breakdown:")

                    # TONE is most critical - give detailed feedback
                    tone_score = dimension_scores.get("tone", 7.0)
                    if tone_score < 8.0:
                        feedback_parts.append(f"  ⚠️ TONE ({tone_score}/10) - CRITICAL ISSUE")
                        feedback_parts.append("     → Check formality level: Are you too formal or too casual?")
                        feedback_parts.append("     → Check warmth: Is the tone personal enough (or too personal)?")
                        feedback_parts.append("     → Check confidence: Are you too assertive or too humble?")
                        feedback_parts.append("")

                    # Other dimensions
                    structure_score = dimension_scores.get("structure", 7.0)
                    if structure_score < 7.5:
                        feedback_parts.append(f"  • Structure ({structure_score}/10)")
                        feedback_parts.append("     → Match their sentence length patterns")
                        feedback_parts.append("     → Check if you need more/fewer questions")

                    vocab_score = dimension_scores.get("vocabulary", 7.0)
                    if vocab_score < 7.5:
                        feedback_parts.append(f"  • Vocabulary ({vocab_score}/10)")
                        feedback_parts.append("     → Use similar word complexity and phrases")
                        feedback_parts.append("     → Check if you're using their signature terms")

                feedback_parts.append("")

                # Show specific pattern differences
                pattern_matches = voice_match_result.get("pattern_matches", {})
                differences = pattern_matches.get("differences", [])
                if differences:
                    feedback_parts.append("Specific Issues:")
                    for diff in differences[:3]:  # Top 3 differences
                        feedback_parts.append(f"  • {diff}")
                else:
                    feedback_parts.append("  • Voice doesn't match samples well enough")

                # Add concrete examples from sample posts
                if sample_posts and len(sample_posts) > 0 and voice_profile:
                    feedback_parts.append("")
                    feedback_parts.append("✏️ REFERENCE EXAMPLES:")
                    feedback_parts.append("Study how they actually write:")
                    feedback_parts.append("")

                    # Show tone guidance from voice profile
                    tone_data = voice_profile.get("tone", {})
                    if tone_data:
                        formality = tone_data.get("formality_score", 5)
                        warmth = tone_data.get("warmth_score", 5)

                        feedback_parts.append(f"Their Style: Formality={formality}/10, Warmth={warmth}/10")

                        # Show actual phrase examples if available
                        examples = tone_data.get("examples", {})
                        if examples.get("signature_phrases"):
                            feedback_parts.append(f"They often say: \"{examples['signature_phrases'][0]}\"")

                        feedback_parts.append("")

                    # Show excerpt from first sample post
                    first_sample = sample_posts[0]
                    # Get opening (first 150 chars)
                    opening = first_sample[:150].strip()
                    if len(first_sample) > 150:
                        # Find sentence break
                        last_period = opening.rfind('.')
                        last_question = opening.rfind('?')
                        last_exclamation = opening.rfind('!')
                        sentence_end = max(last_period, last_question, last_exclamation)
                        if sentence_end > 50:
                            opening = opening[:sentence_end + 1]
                        else:
                            opening = opening + "..."

                    feedback_parts.append("Example Opening:")
                    feedback_parts.append(f'  "{opening}"')
                    feedback_parts.append("")
                    feedback_parts.append("↑ Match THIS style, not generic LinkedIn voice")
                    feedback_parts.append("")

        # Style issues
        if not style_result["passed"]:
            feedback_parts.append("\nSTYLE ISSUES:")
            for issue in style_result["issues"]:
                feedback_parts.append(f"  - {issue}")

        # Quality issues
        if not quality_metrics.get("meets_word_count", False):
            word_count = quality_metrics.get("word_count", 0)
            feedback_parts.append(
                f"\n  - Word count is {word_count} (need 200-300)"
            )

        if not quality_metrics.get("meets_burstiness", False):
            burstiness = quality_metrics.get("burstiness_score", 0)
            feedback_parts.append(
                f"  - Sentence variety too low (burstiness: {burstiness:.1f}, need >8.0)"
            )
            feedback_parts.append("    Mix short punchy sentences with longer ones!")

        # Fact confidence
        fact_confidence = fact_result.get("average_confidence", 1.0)
        if fact_confidence < 0.6:
            feedback_parts.append(
                f"\n  - Some claims have low confidence ({fact_confidence:.2f})"
            )
            feedback_parts.append("    Be more specific with data and sources")

        if not feedback_parts:
            return "Minor improvements needed. Try to add more personality and match the executive's voice better."

        return "\n".join(feedback_parts)
