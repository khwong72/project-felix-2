"""
Apollo.io API Service - Handles company enrichment and executive search.
"""
import httpx
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.logging import logger
from urllib.parse import urlparse


class ApolloService:
    """Service for interacting with Apollo.io API for company enrichment."""

    def __init__(self):
        self.api_key = settings.APOLLO_API_KEY
        self.base_url = "https://api.apollo.io/v1"

    def _extract_domain(self, url: str) -> str:
        """
        Extract clean domain from URL.

        Args:
            url: Company URL (can be https://www.company.com or just company.com)

        Returns:
            Clean domain (e.g., "company.com")
        """
        # Add https:// if no protocol specified
        if not url.startswith(('http://', 'https://')):
            url = f'https://{url}'

        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path

        # Remove www. prefix if present
        if domain.startswith('www.'):
            domain = domain[4:]

        return domain

    def enrich_company(self, domain: str) -> Dict[str, Any]:
        """
        Enrich company data using Apollo Organization Enrichment API.

        Args:
            domain: Company domain (e.g., "google.com" or "https://google.com")

        Returns:
            Dict containing:
                - name: Company name
                - industry: Industry
                - size: Company size
                - description: Company description
                - linkedin_url: Company LinkedIn URL
        """
        clean_domain = self._extract_domain(domain)
        logger.info(f"[ApolloService] Enriching company: {clean_domain}")

        try:
            headers = {
                "Content-Type": "application/json",
                "Cache-Control": "no-cache",
                "X-Api-Key": self.api_key
            }

            payload = {
                "domain": clean_domain
            }

            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self.base_url}/organizations/enrich",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()

            data = response.json()

            # Extract organization data
            org = data.get("organization", {})

            if not org:
                raise Exception(f"Company not found: {clean_domain}")

            # DEBUG: Log the complete Apollo response to see what fields we actually get
            import json as json_module
            logger.info(
                f"[ApolloService] Raw Apollo API response for {clean_domain}:",
                extra={"apollo_response": json_module.dumps(org, indent=2, default=str)}
            )

            # Extract relevant fields
            result = {
                "name": org.get("name", clean_domain.split('.')[0].title()),
                "industry": org.get("industry") or org.get("primary_industry") or "Technology",
                "size": self._format_company_size(org.get("estimated_num_employees")),
                "description": org.get("short_description") or org.get("description") or f"{org.get('name', 'Company')} - Industry leader",
                "linkedin_url": org.get("linkedin_url"),
                "website": org.get("website_url", f"https://{clean_domain}"),
                "tags": self._extract_company_tags(org)
            }

            logger.info(
                f"[ApolloService] Company enriched successfully: {result['name']}",
                extra={
                    "company": result['name'],
                    "industry": result['industry']
                }
            )

            return result

        except httpx.HTTPStatusError as e:
            logger.error(
                f"[ApolloService] HTTP error: {e.response.status_code} - {e.response.text}"
            )
            raise Exception(f"Apollo API error: {e.response.status_code}. Check your API key and domain.")

        except httpx.TimeoutException:
            logger.error("[ApolloService] Request timeout")
            raise Exception("Apollo API timeout. Please try again.")

        except Exception as e:
            logger.error(f"[ApolloService] Unexpected error: {str(e)}", exc_info=True)
            raise

    def find_executives(
        self,
        domain: str,
        limit: int = 10,
        min_seniority: str = "vp"
    ) -> List[Dict[str, Any]]:
        """
        Find executives at a company using Apollo People Search API.

        Args:
            domain: Company domain
            limit: Maximum number of executives to return (default: 10)
            min_seniority: Minimum seniority level (default: "vp")

        Returns:
            List of executives with:
                - name: Full name
                - title: Job title
                - linkedin_url: LinkedIn profile URL
                - seniority: Seniority level
        """
        clean_domain = self._extract_domain(domain)
        logger.info(f"[ApolloService] Finding executives at: {clean_domain}")

        try:
            headers = {
                "Content-Type": "application/json",
                "Cache-Control": "no-cache",
                "X-Api-Key": self.api_key
            }

            # Search for senior executives
            payload = {
                "q_organization_domains": clean_domain,
                "person_seniorities": ["founder", "c_suite", "vp", "director"],
                "per_page": limit,
                "page": 1
            }

            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self.base_url}/people/search",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()

            data = response.json()

            # Extract people
            people = data.get("people", [])

            if not people:
                logger.warning(f"[ApolloService] No executives found for {clean_domain}")
                return []

            # Format results
            executives = []
            for person in people[:limit]:
                # Filter for executive titles
                title = person.get("title", "")
                if self._is_executive_title(title):
                    executive = {
                        "name": person.get("name", "Unknown"),
                        "title": title,
                        "linkedin_url": person.get("linkedin_url"),
                        "seniority": person.get("seniority", "").replace('_', ' ').title()
                    }
                    executives.append(executive)

            logger.info(
                f"[ApolloService] Found {len(executives)} executives",
                extra={"count": len(executives), "domain": clean_domain}
            )

            return executives

        except httpx.HTTPStatusError as e:
            logger.error(
                f"[ApolloService] HTTP error: {e.response.status_code} - {e.response.text}"
            )
            # Don't fail the entire onboarding if exec search fails
            logger.warning(f"[ApolloService] Continuing without executives for {clean_domain}")
            return []

        except Exception as e:
            logger.error(f"[ApolloService] Error finding executives: {str(e)}", exc_info=True)
            # Don't fail the entire onboarding
            return []

    def _is_executive_title(self, title: str) -> bool:
        """Check if title indicates an executive role."""
        if not title:
            return False

        title_lower = title.lower()
        executive_keywords = [
            'ceo', 'cto', 'cfo', 'coo', 'chief',
            'president', 'founder', 'co-founder',
            'vp', 'vice president', 'svp', 'evp',
            'head of', 'director'
        ]

        return any(keyword in title_lower for keyword in executive_keywords)

    def _format_company_size(self, num_employees: Optional[int]) -> str:
        """Format company size into a readable string."""
        if not num_employees:
            return "Unknown"

        if num_employees < 10:
            return "1-10"
        elif num_employees < 50:
            return "11-50"
        elif num_employees < 200:
            return "51-200"
        elif num_employees < 500:
            return "201-500"
        elif num_employees < 1000:
            return "501-1000"
        elif num_employees < 5000:
            return "1000-5000"
        else:
            return "5000+"

    def _extract_company_tags(self, org: Dict[str, Any]) -> List[str]:
        """
        Extract relevant tags/keywords from company data for news checking.

        Args:
            org: Organization data from Apollo API

        Returns:
            List of tags/keywords (e.g., ["crypto", "blockchain", "DeFi"])
        """
        tags = []

        logger.info(
            f"[ApolloService] Extracting tags from org data. Available fields: {list(org.keys())}"
        )

        # Extract from industry (ALWAYS include industry)
        industry = org.get("industry") or org.get("primary_industry")
        if industry:
            tags.append(industry)
            logger.info(f"[ApolloService] Added industry tag: {industry}")
        else:
            logger.warning("[ApolloService] No industry field found in Apollo response")

        # Extract from keywords - try multiple possible field names
        keywords_found = False
        possible_keyword_fields = [
            "keywords",
            "keyword_tags",
            "organization_keywords",
            "tags",
            "organization_tags",
            "keyword"
        ]

        for field_name in possible_keyword_fields:
            if org.get(field_name):
                keywords = org.get(field_name)
                logger.info(f"[ApolloService] Found keywords in field '{field_name}': {type(keywords)}")

                # Handle list of strings
                if isinstance(keywords, list):
                    extracted = []
                    for kw in keywords:
                        if isinstance(kw, str):
                            extracted.append(kw)
                        elif isinstance(kw, dict):
                            # Might be objects with 'name' or 'value' field
                            name = kw.get("name") or kw.get("value") or kw.get("tag")
                            if name:
                                extracted.append(name)
                    if extracted:
                        tags.extend(extracted)
                        logger.info(f"[ApolloService] Added {len(extracted)} keywords from '{field_name}' list")
                        keywords_found = True
                        break

                # Handle comma-separated string
                elif isinstance(keywords, str):
                    keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]
                    if keyword_list:
                        tags.extend(keyword_list)
                        logger.info(f"[ApolloService] Added {len(keyword_list)} keywords from '{field_name}' string")
                        keywords_found = True
                        break

        if not keywords_found:
            logger.warning(
                f"[ApolloService] No keywords found in any of these fields: {possible_keyword_fields}"
            )

        # Extract from industry tag IDs or labels
        if org.get("industry_tag_ids"):
            tag_ids = org.get("industry_tag_ids", [])
            tags.extend(tag_ids)
            logger.info(f"[ApolloService] Added {len(tag_ids)} industry tag IDs")

        if org.get("industry_tags"):
            industry_tags = org.get("industry_tags", [])
            if isinstance(industry_tags, list):
                tags.extend(industry_tags)
                logger.info(f"[ApolloService] Added {len(industry_tags)} industry tags")

        # Extract from technology names - check multiple field variations
        tech_fields = ["technologies", "technology", "tech_stack", "technology_names"]
        for tech_field in tech_fields:
            if org.get(tech_field):
                techs = org.get(tech_field, [])
                if isinstance(techs, list):
                    tech_count = 0
                    # Can be list of strings or list of dicts
                    for tech in techs[:5]:  # Limit to top 5
                        if isinstance(tech, dict):
                            tech_name = tech.get("name") or tech.get("technology") or tech.get("value")
                            if tech_name:
                                tags.append(tech_name)
                                tech_count += 1
                        elif isinstance(tech, str):
                            tags.append(tech)
                            tech_count += 1
                    if tech_count > 0:
                        logger.info(f"[ApolloService] Added {tech_count} technology tags from '{tech_field}'")
                        break

        # Extract from subindustry
        if org.get("subindustry"):
            tags.append(org.get("subindustry"))
            logger.info(f"[ApolloService] Added subindustry tag: {org.get('subindustry')}")

        # Extract keywords from description
        description = org.get("short_description") or org.get("description") or ""
        if description:
            # Extract potential keywords from description
            # Look for common tech/business terms
            desc_lower = description.lower()
            keyword_patterns = [
                "AI", "artificial intelligence", "machine learning", "blockchain",
                "crypto", "cryptocurrency", "DeFi", "fintech", "SaaS", "cloud",
                "analytics", "data science", "cybersecurity", "automation", "IoT",
                "mobile", "e-commerce", "marketplace", "platform", "B2B", "B2C",
                "enterprise", "software", "technology", "digital", "innovation",
                "payments", "API", "infrastructure", "security", "privacy"
            ]
            desc_tag_count = 0
            for pattern in keyword_patterns:
                if pattern.lower() in desc_lower:
                    tags.append(pattern)
                    desc_tag_count += 1
            if desc_tag_count > 0:
                logger.info(f"[ApolloService] Extracted {desc_tag_count} tags from description")

        # Clean and deduplicate tags
        tags = [tag.strip() for tag in tags if tag and isinstance(tag, str) and tag.strip()]
        tags_before_dedup = len(tags)
        tags = list(dict.fromkeys(tags))  # Remove duplicates while preserving order

        logger.info(
            f"[ApolloService] Cleaned tags: {tags_before_dedup} -> {len(tags)} (after deduplication)"
        )

        # EMERGENCY FALLBACK: If we still have 0 tags, force some based on industry
        if len(tags) == 0:
            logger.warning("[ApolloService] Zero tags extracted! Using emergency fallback")
            industry = org.get("industry") or org.get("primary_industry") or "Technology"
            tags = [industry, "business", "innovation", "technology", "industry trends"]
            logger.info(f"[ApolloService] Emergency fallback provided {len(tags)} tags: {tags}")

        # Limit to 10 most relevant tags
        tags = tags[:10]

        logger.info(
            f"[ApolloService] Final extracted tags ({len(tags)}): {tags}",
            extra={"tags": tags}
        )

        return tags
