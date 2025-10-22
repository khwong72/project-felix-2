"""
Writer Agent - Generates LinkedIn post content.
"""
from typing import Dict, List, Any, Optional
from app.agents.base_agent import BaseAgent
from app.core.logging import logger


from app.agents.constants import FORBIDDEN_WORDS, FORBIDDEN_CHARS, WORD_COUNT_MIN, WORD_COUNT_MAX


class WriterAgent(BaseAgent):
    """
    Agent responsible for generating LinkedIn post content.
    """

    def __init__(self):
        super().__init__(name="WriterAgent")

    def generate_content(
        self,
        topic: str,
        research_data: Dict[str, Any],
        executive_voice_samples: List[str],
        voice_profile: Optional[Dict[str, Any]] = None,
        executive_name: str = "the executive",
        style_preset: str = "thought_leadership",
        feedback: Optional[str] = None,
        competitor_patterns: Optional[List[Dict[str, Any]]] = None,
        company_assets: Optional[List[Dict[str, Any]]] = None,
        recent_news: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Generate LinkedIn post content.

        Args:
            topic: The topic to write about
            research_data: Research insights from ResearchAgent
            executive_voice_samples: Sample posts from the executive for voice matching
            voice_profile: Detailed voice profile from VoiceAnalysisAgent
            executive_name: Name of the executive
            style_preset: Style preset to use
            feedback: Feedback from previous iteration (if retry)
            competitor_patterns: Optional list of competitor posts for style differentiation
            company_assets: Optional list of relevant company assets (white papers, case studies)
            recent_news: Optional list of recent industry news articles

        Returns:
            Dict containing generated content and metadata
        """
        logger.info(
            f"[WriterAgent] Generating content for topic: {topic}",
            extra={"has_feedback": feedback is not None},
        )

        # Build system prompt
        system_prompt = self._build_system_prompt(
            executive_voice_samples, voice_profile, executive_name, style_preset
        )

        # Build user message
        user_message = self._build_user_message(
            topic, research_data, feedback, competitor_patterns, company_assets, recent_news
        )

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.8,
                max_tokens=1500,
            )

            content = response["content"].strip()

            logger.info(
                f"[WriterAgent] Content generated",
                extra={"content_length": len(content)},
            )

            return {
                "content": content,
                "usage": response["usage"],
            }

        except Exception as e:
            logger.error(f"[WriterAgent] Content generation failed: {str(e)}")
            raise

    def _build_system_prompt(
        self,
        voice_samples: List[str],
        voice_profile: Optional[Dict[str, Any]],
        executive_name: str,
        style_preset: str
    ) -> str:
        """Build enhanced system prompt using voice profile."""

        # Base instructions with executive context
        prompt = f"""You are ghostwriting a LinkedIn post for {executive_name}.

Your goal: Make this post INDISTINGUISHABLE from their authentic voice.

{'='*70}
⚠️  TONE MATCHING IS THE #1 PRIORITY ⚠️
{'='*70}

The TONE must match {executive_name}'s voice EXACTLY:
- Formality level (casual vs formal word choices, contractions)
- Warmth level (personal/warm vs professional/distant)
- Confidence level (assertive vs humble, certain vs questioning)

BEFORE YOU WRITE:
1. Check their formality score - Do they use contractions? Casual phrases?
2. Check their warmth score - Do they share personal insights? Use "we" vs "I"?
3. Check their confidence score - Do they make bold statements or hedge?

IF YOU GET THE TONE WRONG, THE ENTIRE POST FAILS.

CRITICAL STYLE RULES - YOU MUST FOLLOW THESE EXACTLY:

1. FORBIDDEN CHARACTERS:
   - NEVER use M-dashes (—)
   - Only use regular hyphens (-)

2. FORBIDDEN WORDS - Never use these AI markers:
   {', '.join(FORBIDDEN_WORDS)}

3. WORD COUNT:
   - Must be between {WORD_COUNT_MIN} and {WORD_COUNT_MAX} words
   - This is LinkedIn, not an essay

"""

        # Add detailed voice profile if available
        if voice_profile:
            prompt += self._format_voice_profile(voice_profile)
        else:
            # Fallback to basic instructions
            prompt += """
4. AUTHENTICITY:
   - Sound like a real human, not an AI
   - Use natural, conversational language
   - Include personal insights and opinions
   - Be specific and concrete, not vague
"""

        # Add sample posts for direct reference
        if voice_samples and len(voice_samples) > 0:
            prompt += f"\n{'='*60}\n"
            prompt += f"STUDY THESE EXAMPLES FROM {executive_name.upper()}:\n"
            prompt += f"{'='*60}\n\n"
            for i, sample in enumerate(voice_samples[:5], 1):  # Max 5 samples (increased from 3 for better pattern recognition)
                prompt += f"Sample Post {i}:\n{sample}\n\n"

            prompt += f"""
CRITICAL: Study these posts carefully. Notice:
- The specific words and phrases they use
- How they structure their thoughts
- Their opening and closing styles
- Sentence rhythm and length patterns
- Level of formality/informality
- Use of questions, data, or stories

Your generated post MUST feel like it came from the same person.
"""
        else:
            prompt += "\nNo voice samples available. Use professional but authentic LinkedIn voice.\n"

        # Add style preset context
        prompt += f"""

CONTENT APPROACH: {style_preset}
"""
        if style_preset == "thought_leadership":
            prompt += "- Share insights and perspectives\n- Lead with expertise\n- Provide value to readers"
        elif style_preset == "story_telling":
            prompt += "- Use narrative and personal anecdotes\n- Make it relatable\n- Draw readers in with story"
        elif style_preset == "educational":
            prompt += "- Teach something valuable\n- Be clear and actionable\n- Help readers learn"
        elif style_preset == "provocative":
            prompt += "- Challenge assumptions\n- Spark discussion\n- Take a strong stance"

        prompt += """

OUTPUT REQUIREMENTS:
- Return ONLY the LinkedIn post content
- No meta-commentary, no explanations, no quotation marks
- Ready to publish exactly as-is
- Must sound EXACTLY like the sample posts above
"""

        return prompt

    def _format_voice_profile(self, profile: Dict[str, Any]) -> str:
        """Format voice profile into detailed instructions."""

        formatted = "\n" + "="*60 + "\n"
        formatted += "VOICE PROFILE - FOLLOW THESE PATTERNS EXACTLY:\n"
        formatted += "="*60 + "\n\n"

        # TONE SCORES - MOST CRITICAL SECTION (moved to top)
        if "tone" in profile:
            tone = profile["tone"]
            formatted += "🎯 TONE SCORES - YOUR #1 PRIORITY:\n"
            formatted += "="*60 + "\n"

            # Display the three key scores prominently
            formality = tone.get("formality_score", 5)
            warmth = tone.get("warmth_score", 5)
            confidence = tone.get("confidence_score", 5)

            formatted += f"📊 FORMALITY: {formality}/10\n"
            if formality <= 3:
                formatted += "   → Very casual, conversational language\n"
            elif formality <= 5:
                formatted += "   → Balanced, accessible professional tone\n"
            elif formality <= 7:
                formatted += "   → Professional with some formality\n"
            else:
                formatted += "   → Very formal, corporate language\n"

            formatted += f"\n📊 WARMTH: {warmth}/10\n"
            if warmth <= 3:
                formatted += "   → Distant, objective, business-focused\n"
            elif warmth <= 5:
                formatted += "   → Neutral professional tone\n"
            elif warmth <= 7:
                formatted += "   → Warm and personable\n"
            else:
                formatted += "   → Very warm, personal, emotionally engaged\n"

            formatted += f"\n📊 CONFIDENCE: {confidence}/10\n"
            if confidence <= 3:
                formatted += "   → Humble, questioning, seeks input\n"
            elif confidence <= 5:
                formatted += "   → Balanced perspective sharing\n"
            elif confidence <= 7:
                formatted += "   → Confident assertions with evidence\n"
            else:
                formatted += "   → Very bold, definitive statements\n"

            formatted += "\n"

            # Contractions and passive voice usage
            contractions = tone.get("contractions_usage", "occasional")
            passive = tone.get("passive_voice_usage", "rare")
            formatted += f"CONTRACTIONS: {contractions.upper()}\n"
            if contractions == "frequent":
                formatted += "   → Use contractions liberally (it's, don't, can't, we're)\n"
            elif contractions == "occasional":
                formatted += "   → Use some contractions but not every sentence\n"
            elif contractions == "rare":
                formatted += "   → Mostly avoid contractions, use full forms\n"
            else:  # never
                formatted += "   → NEVER use contractions, always full forms\n"

            formatted += f"\nPASSIVE VOICE: {passive.upper()}\n"
            if passive == "frequent":
                formatted += "   → Often use passive constructions\n"
            elif passive == "occasional":
                formatted += "   → Mix passive and active voice\n"
            else:  # rare or never
                formatted += "   → Prefer active voice, strong verbs\n"

            # Show actual phrase examples if available
            if "examples" in tone:
                examples = tone["examples"]
                formatted += "\n"

                if examples.get("formal_phrases"):
                    formatted += f"FORMAL PHRASES THEY USE: {', '.join(examples['formal_phrases'][:3])}\n"

                if examples.get("casual_phrases"):
                    formatted += f"CASUAL PHRASES THEY USE: {', '.join(examples['casual_phrases'][:3])}\n"

                if examples.get("signature_phrases"):
                    formatted += f"SIGNATURE PHRASES: {', '.join(examples['signature_phrases'][:3])}\n"

            formatted += "\n" + "="*60 + "\n\n"

        # Voice summary
        if "voice_summary" in profile:
            formatted += f"OVERALL STYLE:\n{profile['voice_summary']}\n\n"

        # Sentence structure
        if "sentence_structure" in profile:
            ss = profile["sentence_structure"]
            formatted += "SENTENCE STRUCTURE:\n"
            if "avg_length" in ss:
                formatted += f"- Average sentence length: {ss['avg_length']} words\n"
            if "length_range" in ss:
                formatted += f"- Vary length between: {ss['length_range']} words\n"
            if ss.get("uses_questions"):
                freq = ss.get("question_frequency", "occasionally")
                formatted += f"- Include questions: {freq}\n"
            if ss.get("uses_short_punchy"):
                formatted += "- Use short punchy sentences for emphasis\n"
            if ss.get("uses_long_flowing"):
                formatted += "- Use longer flowing sentences for explanation\n"
            if "paragraph_style" in ss:
                formatted += f"- Paragraph style: {ss['paragraph_style']}\n"
            formatted += "\n"

        # Vocabulary
        if "vocabulary" in profile:
            vocab = profile["vocabulary"]
            formatted += "VOCABULARY:\n"
            if "level" in vocab:
                formatted += f"- Language level: {vocab['level']}\n"
            if vocab.get("common_phrases") and len(vocab["common_phrases"]) > 0:
                formatted += f"- Common phrases to use: {', '.join(vocab['common_phrases'][:5])}\n"
            if vocab.get("favorite_words") and len(vocab["favorite_words"]) > 0:
                formatted += f"- Favorite words: {', '.join(vocab['favorite_words'][:5])}\n"
            if vocab.get("uses_jargon") and vocab.get("jargon_examples"):
                formatted += f"- Industry terms they use: {', '.join(vocab['jargon_examples'][:3])}\n"
            formatted += "\n"

        # Content patterns
        if "content_patterns" in profile:
            cp = profile["content_patterns"]
            formatted += "CONTENT PATTERNS:\n"
            if cp.get("tells_stories"):
                formatted += "- Often uses personal stories or anecdotes\n"
            if cp.get("uses_data"):
                data_style = cp.get("data_style", "statistics")
                formatted += f"- Includes data: {data_style}\n"
            if cp.get("uses_rhetorical_questions"):
                formatted += "- Uses rhetorical questions to engage readers\n"
            if "opening_style" in cp:
                formatted += f"- Opening approach: {cp['opening_style']}\n"
            if "closing_style" in cp:
                formatted += f"- Closing approach: {cp['closing_style']}\n"
            formatted += "\n"

        # Formatting
        if "formatting" in profile:
            fmt = profile["formatting"]
            formatted += "FORMATTING:\n"
            if "line_breaks_frequency" in fmt:
                formatted += f"- Line breaks: {fmt['line_breaks_frequency']}\n"
            if fmt.get("uses_emojis"):
                formatted += "- Uses emojis occasionally\n"
            if fmt.get("uses_bullet_points"):
                formatted += "- Sometimes uses bullet points\n"
            if fmt.get("uses_hashtags"):
                count = fmt.get("hashtag_count", "2-3")
                formatted += f"- Include hashtags: {count}\n"
            formatted += "\n"

        # Specific instructions
        if "specific_instructions" in profile and len(profile["specific_instructions"]) > 0:
            formatted += "SPECIFIC INSTRUCTIONS:\n"
            for i, instruction in enumerate(profile["specific_instructions"][:5], 1):
                formatted += f"{i}. {instruction}\n"
            formatted += "\n"

        return formatted

    def _build_user_message(
        self,
        topic: str,
        research_data: Dict[str, Any],
        feedback: Optional[str],
        competitor_patterns: Optional[List[Dict[str, Any]]] = None,
        company_assets: Optional[List[Dict[str, Any]]] = None,
        recent_news: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """Build user message with research, company assets, news, and optional feedback."""

        message = f"Topic: {topic}\n\n"

        # Add research insights
        if "insights" in research_data:
            message += "RESEARCH INSIGHTS:\n\n"
            for i, insight in enumerate(research_data["insights"], 1):
                if isinstance(insight, dict):
                    message += f"{i}. {insight.get('insight', '')}\n"
                    message += f"   Context: {insight.get('context', '')}\n\n"
                else:
                    message += f"{i}. {insight}\n\n"

        # Add company assets for authoritative context
        if company_assets and len(company_assets) > 0:
            message += "\nCOMPANY ASSETS (use these for credibility and specific examples):\n\n"
            for i, asset in enumerate(company_assets, 1):
                message += f"{i}. {asset.get('title', 'Untitled')}\n"
                message += f"   Type: {asset.get('asset_type', 'N/A')}\n"
                content_preview = asset.get('content', '')[:200]
                message += f"   Summary: {content_preview}...\n"
                if asset.get('url'):
                    message += f"   URL: {asset.get('url')}\n"
                message += "\n"

        # Add recent news for timely context
        if recent_news and len(recent_news) > 0:
            message += "\nRECENT INDUSTRY NEWS (use for timely angles and hooks):\n\n"
            for i, article in enumerate(recent_news, 1):
                message += f"{i}. {article.get('title', 'Untitled')}\n"
                message += f"   Source: {article.get('source', 'Unknown')}\n"
                if article.get('description'):
                    message += f"   Summary: {article.get('description')}\n"
                message += "\n"

        # Add competitor patterns for differentiation
        if competitor_patterns and len(competitor_patterns) > 0:
            message += "\nCOMPETITOR POSTS (analyze their style but differentiate yours):\n\n"
            for i, comp in enumerate(competitor_patterns, 1):
                message += f"{i}. By {comp.get('competitor_name', 'Unknown')} from {comp.get('company_name', 'Unknown Company')}\n"
                content_preview = comp.get('content', '')[:150]
                message += f"   Content: {content_preview}...\n"
                message += f"   → Notice their approach, but make yours distinct and better\n\n"

        # Add feedback if this is a retry
        if feedback:
            message += f"\n⚠️ PREVIOUS ATTEMPT HAD ISSUES - ADDRESS THESE:\n{feedback}\n\n"

        message += "\nGenerate a LinkedIn post on this topic now."

        return message
