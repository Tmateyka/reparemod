import argparse
import logging
from datetime import datetime
from pathlib import Path

from tqdm.contrib.logging import logging_redirect_tqdm

from repare.pedigree_reconstructor import PedigreeReconstructor


def parse_arguments():
    parser = argparse.ArgumentParser(description="Reconstruct (ancient) pedigrees from pairwise kinship relations.")
    parser.add_argument("-n", "--nodes", type=str, required=True, help="Path to the nodes CSV file.")
    parser.add_argument("-r", "--relations", type=str, required=True, help="Path to the relations CSV file.")
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=datetime.now().strftime("repare_output_%Y%m%d_%H%M%S"),
        help=(
            "Directory to save the output files. Defaults to repare_output_<YYYYMMDD_HHMMSS> in the current directory."
        ),
    )
    parser.add_argument(
        "-m",
        "--max_candidate_pedigrees",
        type=int,
        default=1000,
        help="Number of pedigrees to keep after each iteration. Defaults to 1000.",
    )
    parser.add_argument(
        "-e",
        "--epsilon",
        type=float,
        default=0.2,
        help="Parameter for adapted epsilon-greedy sampling at the end of each algorithm iteration. Defaults to 0.2.",
    )
    parser.add_argument("-s", "--seed", type=int, default=42, help="Random seed for reproducibility. Defaults to 42.")
    parser.add_argument("-d", "--do_not_plot", action="store_false", help="Do not plot reconstructed pedigree(s).")
    parser.add_argument(
        "-w", "--write_alternates", action="store_true", help="Write outputs of alternate pedigrees to disk."
    )
    parser.add_argument(
        "--third-degree-mode",
        choices=["tiebreak", "strict", "hard"],
        default="tiebreak",
        help=(
            "How to treat 3rd-degree relations: "
            "tiebreak=use only to break ties (default); "
            "strict=include 3rd-degree inconsistencies in primary score; "
            "hard=discard pedigrees with any 3rd-degree inconsistency."
        ),
    )
    parser.add_argument(
        "--relation-priority",
        choices=["lex", "legacy"],
        default="lex",
        help=(
            "How to rank candidate pedigrees. "
            "lex = prioritize preserving 1st-degree over 2nd over 3rd "
            "(rank by broken_1st, broken_2nd, broken_3rd); "
            "legacy = original behavior (minimize total strikes, 3rd-degree as tiebreak)."
        ),
    )
    parser.add_argument(
        "--score-mode",
        choices=["legacy", "kin_llr"],
        default="legacy",
        help="legacy=original strike-based scoring; kin_llr=score using KIN LLR penalties.",
    )
    parser.add_argument(
        "--kin-llr-other-penalty",
        type=float,
        default=3.0,
        help="Extra penalty when implied degree matches neither KIN best nor second guess. Default 3.0.",
    )

    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose output (INFO-level logging).")
    return parser.parse_args()


def main():
    args = parse_arguments()
    logging_level = logging.INFO if args.verbose else logging.WARNING
    logging.basicConfig(level=logging_level, format="%(levelname)s - %(message)s")

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    with logging_redirect_tqdm():
        print("Beginning pedigree reconstruction...")
        pedigree_reconstructor = PedigreeReconstructor(
            relations_path=args.relations,
            nodes_path=args.nodes,
            outputs_dir=output_dir,
            max_candidate_pedigrees=args.max_candidate_pedigrees,
            epsilon=args.epsilon,
            plot=args.do_not_plot,
            write_alternate_pedigrees=args.write_alternates,
            random_seed=args.seed,
            third_degree_mode=args.third_degree_mode,
            relation_priority=args.relation_priority,
            score_mode=args.score_mode,
            kin_llr_other_penalty=args.kin_llr_other_penalty,
        )
        pedigree_reconstructor.find_best_pedigree()
    print(f"Finished pedigree reconstruction. Outputs written to {output_dir.resolve()}.")


if __name__ == "__main__":
    main()
