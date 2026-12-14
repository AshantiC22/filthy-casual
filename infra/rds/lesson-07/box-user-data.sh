#!/bin/bash
# Test box for Lesson 7: just a Postgres client and jq. No web server, no inbound ports.
set -eux
dnf install -y jq
dnf install -y postgresql18 || dnf install -y postgresql17 || dnf install -y postgresql16 || dnf install -y postgresql15
