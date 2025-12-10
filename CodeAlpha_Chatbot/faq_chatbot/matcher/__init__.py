"""Similarity Matcher component for finding best FAQ matches."""

from .similarity_matcher import SimilarityMatcher, MatchResult, EmptyDatabaseError

__all__ = ['SimilarityMatcher', 'MatchResult', 'EmptyDatabaseError']
