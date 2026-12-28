# What is not ours

## In the program

nephron is built with [Blood](https://github.com/anomalyco/blood), and parts of its standard library end up in the binary.

- Blood: MIT, Copyright (c) 2026 Anomaly. [Text](licences/blood.txt)
- Tables of the Unicode Character Database, through Blood's `std`: Unicode License V3, Copyright © 1991-2026 Unicode, Inc.
  [Text](licences/unicode.txt)

## In the tests

The captured outputs in `tests/cases` show pieces of other projects: their code, their file names, their history. Each case names
its project in `cwd`, and [tests/sources.json](tests/sources.json) says where that is, at which commit, and under which licence.
The texts are in `tests/licences`. In captured histories the names and addresses of people are made up; the subjects, times and
numbers of pull requests are those of the project. Messages of tools, facts from the npm registry and the page of example.com are
shown as they came.

## The idea

[rtk](https://github.com/rtk-ai/rtk) had it first. nephron shares no code, no tests and no captured outputs with it. The
comparison runs `rtk-oss` 1.4.0, its Apache-2.0 edition.
