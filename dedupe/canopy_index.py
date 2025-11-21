from __future__ import annotations

import logging
import math
from typing import Iterable

import numpy
from BTrees.Length import Length
from zope.index.text.cosineindex import CosineIndex
from zope.index.text.lexicon import Lexicon
from zope.index.text.setops import mass_weightedUnion
from zope.index.text.textindex import TextIndex

logger = logging.getLogger(__name__)


class CanopyIndex(TextIndex):

    def __init__(self) ->None:
        """Initialize the CanopyIndex with a lexicon and cosine index."""
        self.lexicon = CanopyLexicon()
        self.index = CosineIndex(self.lexicon)
        self._lengths = {}

    def initSearch(self) ->None:
        """Initialize the search by resetting any search-specific state."""
        self.index.initSearch()

    def apply(self, query_list: Iterable[str], threshold: float, start: int
        =0, count: (int | None)=None) ->list[tuple[float, int]]:
        """Apply the query with a threshold and return scored document IDs.
        
        Args:
            query_list: Iterable of query terms
            threshold: Minimum similarity threshold for results
            start: Starting offset for results
            count: Maximum number of results to return
        Returns:
            List of (score, docid) tuples sorted by score descending
        """
        # Convert query terms to word IDs
        word_ids = self.lexicon.sourceToWordIds(query_list)
        if not word_ids:
            return []
            
        # Get weighted term vectors for query
        query_vector = {}
        for word_id in word_ids:
            query_vector[word_id] = self.index._get_frequencies(word_id)
        
        # Calculate query weights
        query_weights = {}
        for word_id in word_ids:
            query_weights[word_id] = self.index._get_weight(word_id)
        
        # Get document vectors and calculate scores
        results = []
        for docid in self._lengths:
            doc_vector = {}
            for word_id in word_ids:
                if word_id in self.index._wordinfo:
                    doc_vector[word_id] = self.index._get_frequency(docid, word_id)
            
            # Calculate cosine similarity
            dot_product = 0.0
            query_norm = 0.0
            doc_norm = 0.0
            
            for word_id in word_ids:
                if word_id in query_weights and word_id in doc_vector:
                    weight = query_weights[word_id]
                    q = query_vector[word_id]
                    d = doc_vector[word_id]
                    dot_product += q * d * weight * weight
                    query_norm += (q * weight) ** 2
                    doc_norm += (d * weight) ** 2
            
            if query_norm == 0 or doc_norm == 0:
                continue
                
            similarity = dot_product / (math.sqrt(query_norm) * math.sqrt(doc_norm))
            
            if similarity >= threshold:
                results.append((similarity, docid))
        
        # Sort results by score descending
        results.sort(reverse=True)
        
        # Apply start and count parameters
        if count is not None:
            return results[start:start+count]
        return results[start:]


class CanopyLexicon(Lexicon):  # pragma: no cover
    def sourceToWordIds(self, last: list | None = None) -> list[int]:
        if last is None:
            last = []
        if not isinstance(self.wordCount, Length):  # type: ignore[has-type]
            self.wordCount = Length(self.wordCount())  # type: ignore[has-type]
        self.wordCount._p_deactivate()
        return list(map(self._getWordIdCreate, last))
