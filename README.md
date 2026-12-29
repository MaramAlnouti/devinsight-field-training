**Live website:** https://devinsight-maram.onrender.com

# DevInsight AI Lite - Week 01

A small Python tool that loads software issues from JSON, validates them,
searches and sorts them, and prints a summary.

**Student:** MARAM ALNOUTI
**GitHub username:** Maram Alnouti

## Setup
    python -m venv .venv
    .venv\Scripts\activate

No external libraries are needed.

## Run
    python src\main.py
    python src\main.py data\invalid_issues.json
    python src\main.py data\empty.json

## Project structure
- `src/` - main.py, storage.py, validator.py, tracker.py
- `data/` - valid, invalid and empty sample inputs
- `docs/` - sample outputs

## Big-O: search_title
`search_title` checks every issue title one by one, so it is O(n),
where n is the number of issues (assuming short titles).
If the number of issues doubles, the work roughly doubles.
## This week's work
https://github.com/MaramAlnouti/devinsight-field-training
## Week 02
- [Requirements](docs/week02/SRS.md)
- [User stories and backlog](docs/week02/user_stories.md)
- [Diagrams](docs/week02/diagrams.md)
- [Project backlog](https://github.com/users/MaramAlnouti/projects/1/views/1)
## Week 03
- Backend code: [backend](backend)
- [API documentation](docs/week03/API.md)
- Run: `python -m uvicorn backend.main:app --reload`
## Week 04
- [Web interface and screenshots](docs/week04/README.md)
## Week 05
- [Classifier and evaluation](ml/README.md)
- [Results](ml/results.md)
## Week 06
- [AI features and security](docs/week06/README.md)
## Week 07
- [Tests and deployment](docs/week07/README.md)
- [Live application](https://devinsight-maram.onrender.com)

## Final delivery
- [Week 08 documentation](docs/week08/README.md)

Copyright (c) 2026 Maram Alnouti. All rights reserved.
