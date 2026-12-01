#!/bin/sh
set -eu
mkdir -p /logs/verifier
chmod 700 /logs/verifier
python /tests/grade.py
