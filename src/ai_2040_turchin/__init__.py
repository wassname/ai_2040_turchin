"""Turchin & Korotayev (2020) Political Stress Indicator evaluated on AI 2040 and AI 2027."""
from .turchin import load_turchin_historical, simulate_psi

__all__ = ["load_turchin_historical", "simulate_psi"]
