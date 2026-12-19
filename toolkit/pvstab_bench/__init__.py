"""pvstab-bench: leakage-aware benchmarks, design-rule replication and sample-size rules for perovskite stability ML."""
from .data import DB_INFO, load_perovskite_db
from .splits import SCHEMES, check_no_leak, iter_splits
from .bench import evaluate, leaderboard
from .rules import REGISTRY, Rule, run_registry, evaluate_rule
from . import power

__version__ = "0.1.0"
__all__ = ["DB_INFO", "load_perovskite_db", "SCHEMES", "iter_splits", "check_no_leak", "evaluate", "leaderboard",
           "REGISTRY", "Rule", "run_registry", "evaluate_rule", "power"]
