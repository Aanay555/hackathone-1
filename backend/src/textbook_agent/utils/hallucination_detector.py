"""Hallucination detector for identifying unverified claims in generated content."""

import logging
import re
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HallucinationFlag:
    """Hallucination detection result."""

    claim: str
    line: int
    confidence: float  # 0.0-1.0 (higher = more likely hallucination)
    flag_type: str  # UNVERIFIED, HALLUCINATION_RISK, OK
    message: str
    suggestion: str = ""


class HallucinationDetector:
    """
    Detect and flag potential hallucinations (unsupported claims).

    A claim is considered unverified if:
    1. It makes a factual assertion
    2. No citation is provided
    3. The claim is not a definition or general statement
    """

    FACTUAL_CLAIM_PATTERNS = [
        r'\b(?:stated|found|shows|proves|demonstrates|indicates|results in)\b',
        r'\b(?:is|are|was|were)\s+(?:the|a)\b.*?(?:first|only|greatest|most)\b',
        r'\b(?:according|based|founded|developed|published)\b',
    ]

    def __init__(self):
        """Initialize detector."""
        pass

    def detect_hallucinations(
        self,
        content: str,
        citations: List[str] = None
    ) -> List[HallucinationFlag]:
        """
        Detect potential hallucinations in content.

        Args:
            content: Markdown content to check
            citations: List of citation IDs present in content

        Returns:
            List of HallucinationFlag objects
        """
        if citations is None:
            citations = []

        flags = []
        lines = content.split("\n")

        for line_num, line in enumerate(lines, start=1):
            # Skip empty lines, code blocks, YAML
            if not line.strip() or line.startswith("```") or line.startswith("---"):
                continue

            # Skip headings
            if line.startswith("#"):
                continue

            # Check for factual claims without citations
            claims = self._extract_claims(line)

            for claim in claims:
                # Check if claim has citation
                has_citation = self._has_citation(line, citations)

                if not has_citation and self._is_factual(claim):
                    confidence = self._calculate_hallucination_confidence(claim, line)

                    flag_type = "UNVERIFIED" if confidence > 0.7 else "HALLUCINATION_RISK"

                    flags.append(
                        HallucinationFlag(
                            claim=claim,
                            line=line_num,
                            confidence=confidence,
                            flag_type=flag_type,
                            message=f"{flag_type}: Factual claim without citation: '{claim}'",
                            suggestion="Add citation: '[text][citation_id]'"
                        )
                    )

        logger.info(f"Detected {len(flags)} potential hallucinations")
        return flags

    def calculate_quality_score(
        self,
        content: str,
        citations: List[str] = None,
        total_claims: int = None
    ) -> float:
        """
        Calculate quality score (0-100) based on citation coverage.

        Args:
            content: Content to score
            citations: List of available citations
            total_claims: Total number of factual claims (for weighting)

        Returns:
            Quality score 0-100
        """
        if citations is None:
            citations = []

        flags = self.detect_hallucinations(content, citations)

        if not flags:
            return 100.0  # No hallucinations detected

        # Score based on ratio of unverified to total content
        num_high_confidence = sum(1 for f in flags if f.confidence > 0.7)
        num_medium_confidence = sum(1 for f in flags if 0.5 <= f.confidence <= 0.7)

        # High confidence hallucinations hurt score more
        hallucination_penalty = (num_high_confidence * 15) + (num_medium_confidence * 5)

        quality_score = max(0, 100 - hallucination_penalty)
        return quality_score

    def generate_report(
        self,
        content: str,
        citations: List[str] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive hallucination report.

        Args:
            content: Content to analyze
            citations: List of citations

        Returns:
            Report dictionary
        """
        if citations is None:
            citations = []

        flags = self.detect_hallucinations(content, citations)
        quality_score = self.calculate_quality_score(content, citations)

        unverified_count = sum(1 for f in flags if f.flag_type == "UNVERIFIED")
        risk_count = sum(1 for f in flags if f.flag_type == "HALLUCINATION_RISK")

        return {
            "quality_score": quality_score,
            "is_quality": quality_score >= 75,
            "total_flags": len(flags),
            "unverified_count": unverified_count,
            "hallucination_risk_count": risk_count,
            "flags": [
                {
                    "line": f.line,
                    "claim": f.claim,
                    "type": f.flag_type,
                    "confidence": round(f.confidence, 3),
                    "message": f.message,
                    "suggestion": f.suggestion
                }
                for f in flags
            ],
            "summary": self._generate_summary(quality_score, unverified_count, risk_count)
        }

    # ===========================
    # Private Methods
    # ===========================

    def _extract_claims(self, line: str) -> List[str]:
        """Extract factual claims from a line."""
        # Simple heuristic: split by sentence boundaries
        sentences = re.split(r'[.!?]\s+', line)
        claims = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        return claims

    def _has_citation(self, line: str, citations: List[str]) -> bool:
        """Check if line contains any citation reference."""
        # Look for [text][id] or [id] citation format
        citation_pattern = r'\[([^\]]+)\]'
        matches = re.findall(citation_pattern, line)

        for match in matches:
            if match in citations or match.isdigit():
                return True

        return False

    def _is_factual(self, claim: str) -> bool:
        """Determine if a claim is likely factual/verifiable."""
        # Skip definitions (usually self-evident)
        if any(phrase in claim.lower() for phrase in ["is a", "is an", "is the", "refers to"]):
            if "definition" in claim.lower() or "means" in claim.lower():
                return False

        # Check for factual claim indicators
        for pattern in self.FACTUAL_CLAIM_PATTERNS:
            if re.search(pattern, claim, re.IGNORECASE):
                return True

        # Check for specific numeric or technical claims
        if any(char.isdigit() for char in claim):
            return True

        # Check for claims about properties or behaviors
        if any(keyword in claim.lower() for keyword in ["causes", "results in", "leads to", "produces", "generates"]):
            return True

        return False

    def _calculate_hallucination_confidence(
        self,
        claim: str,
        line: str
    ) -> float:
        """
        Calculate confidence that this is a hallucination (0.0-1.0).

        Args:
            claim: The claim text
            line: Full line containing claim

        Returns:
            Confidence score (higher = more likely hallucination)
        """
        confidence = 0.5  # Base confidence

        # Increase if claim is very specific
        if any(char.isdigit() for char in claim):
            confidence += 0.2

        # Increase if claim uses technical language
        if any(word in claim.lower() for word in ["algorithm", "parameter", "coefficient", "equation"]):
            confidence += 0.15

        # Increase if claim makes comparisons
        if any(word in claim.lower() for word in ["faster", "slower", "better", "worse", "more", "less"]):
            confidence += 0.1

        # Decrease if claim seems well-known
        if any(word in claim.lower() for word in ["well-known", "famous", "common", "standard"]):
            confidence -= 0.1

        return min(1.0, max(0.0, confidence))

    def _generate_summary(
        self,
        quality_score: float,
        unverified_count: int,
        risk_count: int
    ) -> str:
        """Generate human-readable summary."""
        if quality_score >= 90:
            return "Excellent: Very few unverified claims. Content appears well-grounded."
        elif quality_score >= 75:
            return "Good: Most claims are supported. A few minor unverified claims."
        elif quality_score >= 50:
            return "Fair: Several unverified claims detected. Review and add citations."
        else:
            return "Poor: Many unverified claims. Recommend significant revision and citation."

    # Enhanced T054: Multi-factor confidence scoring and RAG suggestions

    def calculate_multi_factor_confidence(
        self,
        claim: str,
        context: str,
        citation_presence: bool = False,
        rag_results: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Calculate multi-factor confidence score for a claim (T054 enhancement).

        Combines multiple scoring factors:
        - Linguistic markers (complexity, certainty level)
        - Citation presence and quality
        - RAG retrieval results
        - Domain-specific patterns
        - Semantic similarity to known facts

        Args:
            claim: The claim to evaluate
            context: Surrounding context
            citation_presence: Whether claim has citation
            rag_results: Results from RAG retrieval

        Returns:
            Dict with detailed confidence breakdown
        """
        scores = {}

        # Factor 1: Linguistic markers (0-1)
        scores["linguistic"] = self._score_linguistic_markers(claim, context)

        # Factor 2: Citation factor (0-1)
        scores["citation"] = 1.0 if citation_presence else 0.0

        # Factor 3: RAG alignment (0-1)
        scores["rag_alignment"] = self._score_rag_alignment(claim, rag_results)

        # Factor 4: Claim complexity (0-1, higher = more likely to need citation)
        scores["complexity"] = self._score_claim_complexity(claim)

        # Factor 5: Known fact patterns (0-1)
        scores["known_patterns"] = self._score_known_patterns(claim)

        # Weighted combination
        weights = {
            "linguistic": 0.25,
            "citation": 0.30,
            "rag_alignment": 0.25,
            "complexity": 0.10,
            "known_patterns": 0.10
        }

        overall_confidence = sum(
            scores[key] * weights[key]
            for key in weights.keys()
        )

        return {
            "overall_confidence": min(1.0, max(0.0, overall_confidence)),
            "factor_scores": scores,
            "weights": weights,
            "needs_citation": overall_confidence < 0.7,
            "flagged": overall_confidence < 0.5
        }

    def _score_linguistic_markers(self, claim: str, context: str) -> float:
        """Score claim based on linguistic markers.

        High certainty language = higher confidence
        Speculative language = lower confidence
        """
        certainty_words = ["definitely", "certainly", "proved", "always", "never"]
        uncertainty_words = ["may", "might", "seems", "appears", "possibly", "reportedly"]

        claim_lower = claim.lower()
        score = 0.5  # Start neutral

        for word in certainty_words:
            if word in claim_lower:
                score += 0.1

        for word in uncertainty_words:
            if word in claim_lower:
                score -= 0.1

        return min(1.0, max(0.0, score))

    def _score_rag_alignment(
        self,
        claim: str,
        rag_results: List[Dict[str, Any]] = None
    ) -> float:
        """Score claim alignment with RAG retrieval results.

        Args:
            claim: Claim to score
            rag_results: RAG retrieval results

        Returns:
            Alignment score 0-1
        """
        if not rag_results:
            return 0.3  # Default score if no RAG results

        # Check relevance and similarity of top results
        if len(rag_results) > 0:
            top_result = rag_results[0]
            # Assume RAG results have similarity/relevance score
            similarity = top_result.get("similarity", 0.0)
            return min(1.0, similarity / 0.8)  # Normalize to 0-1 range

        return 0.3

    def _score_claim_complexity(self, claim: str) -> float:
        """Score claim complexity (more complex = higher score).

        Complex claims need more support.
        """
        # Count clauses and technical terms
        clause_count = claim.count(',') + claim.count('and')
        technical_terms = len([w for w in claim.split() if len(w) > 8])

        complexity = min(0.9, (clause_count + technical_terms) / 10)
        return complexity

    def _score_known_patterns(self, claim: str) -> float:
        """Score based on known, well-established patterns.

        Args:
            claim: Claim to evaluate

        Returns:
            Score 0-1
        """
        known_patterns = [
            "machine learning", "artificial intelligence", "python",
            "neural network", "algorithm", "data science"
        ]

        claim_lower = claim.lower()
        for pattern in known_patterns:
            if pattern in claim_lower:
                return 0.8  # High confidence for known patterns

        return 0.5  # Default if no known patterns

    def generate_rag_suggestions(
        self,
        flags: List[HallucinationFlag],
        rag_service=None
    ) -> Dict[str, List[str]]:
        """Generate RAG-based suggestions for flagged claims (T054 enhancement).

        Args:
            flags: List of hallucination flags
            rag_service: RAG service for retrieving supporting documents

        Returns:
            Dict mapping claim IDs to suggestions
        """
        suggestions = {}

        if not rag_service:
            return suggestions

        for flag in flags:
            if flag.flag_type == "UNVERIFIED":
                try:
                    # Query RAG for supporting documents
                    results = rag_service.retrieve(
                        query=flag.claim,
                        top_k=3
                    )

                    docs = [r.get("source", "Unknown") for r in results]
                    suggestions[flag.claim] = docs

                except Exception as e:
                    logger.warning(f"RAG retrieval failed for claim: {e}")
                    suggestions[flag.claim] = ["RAG retrieval unavailable"]

        return suggestions

    def advanced_flagging_strategy(
        self,
        flags: List[HallucinationFlag],
        priority_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """Advanced flagging strategy with priority levels (T054 enhancement).

        Args:
            flags: List of hallucination flags
            priority_threshold: Threshold for marking as high priority

        Returns:
            Dict with categorized and prioritized flags
        """
        categorized = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": []
        }

        for flag in flags:
            # Calculate priority based on confidence and type
            if flag.confidence >= priority_threshold:
                if flag.flag_type == "HALLUCINATION_RISK":
                    categorized["critical"].append(flag)
                else:
                    categorized["high"].append(flag)
            elif flag.confidence >= 0.5:
                categorized["medium"].append(flag)
            else:
                categorized["low"].append(flag)

        # Sort each category by confidence
        for category in categorized:
            categorized[category].sort(
                key=lambda x: x.confidence,
                reverse=True
            )

        return {
            "total_flags": len(flags),
            "by_priority": categorized,
            "summary": {
                "critical": len(categorized["critical"]),
                "high": len(categorized["high"]),
                "medium": len(categorized["medium"]),
                "low": len(categorized["low"])
            }
        }

    def get_confidence_report(
        self,
        content: str,
        citations: List[str] = None,
        rag_results: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get comprehensive confidence report for content (T054 enhancement).

        Args:
            content: Content to analyze
            citations: List of citations
            rag_results: RAG retrieval results

        Returns:
            Comprehensive confidence report
        """
        flags = self.detect_hallucinations(content, citations)

        # Calculate overall confidence
        if flags:
            avg_confidence = sum(f.confidence for f in flags) / len(flags)
            content_confidence = 1.0 - avg_confidence
        else:
            content_confidence = 1.0

        # Get multi-factor analysis
        sentences = content.split('.')
        factor_analyses = []
        for sentence in sentences[:5]:  # Analyze first 5 sentences
            analysis = self.calculate_multi_factor_confidence(
                sentence.strip(),
                content,
                bool(citations),
                rag_results
            )
            factor_analyses.append(analysis)

        return {
            "overall_confidence": content_confidence,
            "flags": flags,
            "flagging_summary": self.advanced_flagging_strategy(flags),
            "multi_factor_sample": factor_analyses,
            "recommendations": self._generate_recommendations(flags, content_confidence)
        }

    def _generate_recommendations(
        self,
        flags: List[HallucinationFlag],
        confidence: float
    ) -> List[str]:
        """Generate recommendations based on flags.

        Args:
            flags: List of hallucination flags
            confidence: Overall content confidence

        Returns:
            List of recommendation strings
        """
        recommendations = []

        if confidence < 0.5:
            recommendations.append("Critical: Major revision needed with extensive citation support")
        elif confidence < 0.7:
            recommendations.append("Important: Add citations for high-confidence claims")
        elif confidence < 0.85:
            recommendations.append("Recommended: Review and strengthen citations for complex claims")

        if len(flags) > len(set(f.claim for f in flags)) * 0.5:
            recommendations.append("Consider expanding source material or reducing novel claims")

        if all(f.flag_type == "UNVERIFIED" for f in flags):
            recommendations.append("Add citations from authoritative sources")

        return recommendations or ["Content appears well-grounded and verified"]
