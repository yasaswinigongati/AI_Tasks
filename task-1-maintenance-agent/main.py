"""Command line entry point.

python main.py                         interactive mode
python main.py "Motor is overheating"  single complaint
python main.py --file FILE             one complaint per line
python main.py --list                  show stored records
"""
import argparse
import json

from dotenv import load_dotenv

import database
from classifier import classify, create_client


def process(complaint: str, client) -> None:
    result = classify(complaint, client)
    record_id = database.save(result)
    print(json.dumps({"id": record_id, **result.model_dump(mode="json")}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Intelligent Maintenance Agent")
    parser.add_argument("complaint", nargs="?")
    parser.add_argument("--file", help="text file with one complaint per line")
    parser.add_argument("--list", action="store_true", help="show stored records")
    args = parser.parse_args()

    load_dotenv()
    if args.list:
        print(json.dumps(database.fetch_all(), indent=2))
        return

    client = create_client()
    if client is None:
        print("No LLM_API_KEY found. Using keyword rules.")

    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            for line in filter(str.strip, handle):
                process(line, client)
    elif args.complaint is not None:
        try:
            process(args.complaint, client)
        except ValueError as error:
            parser.error(str(error))
    else:
        while complaint := input("\nComplaint (blank to quit): ").strip():
            process(complaint, client)


if __name__ == "__main__":
    main()
