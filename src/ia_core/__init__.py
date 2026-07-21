"""Núcleo compartido vendorizado (subset usado por este proyecto)."""
from .metrics import recall_at_k, mrr, ndcg_at_k
__all__ = ['recall_at_k', 'mrr', 'ndcg_at_k']
