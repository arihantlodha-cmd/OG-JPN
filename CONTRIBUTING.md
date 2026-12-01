# Contributing to OG-JPN

Corrections and better Japanese data are very welcome.

## Report a problem or ask a question
Open an issue at https://github.com/arihantlodha-cmd/OG-JPN/issues. For a wrong number, please say which page or script
produced it and, if you can, link the source you compared it with.

## Get help
For help installing or using the model, open an issue with the `question` label or a plain issue that says what you
ran, what you expected and what happened, including the full error. This is a one-person project, so replies may take a
while.

## Set up and test
You need [uv](https://docs.astral.sh/uv/).

    make install        # create .venv with development dependencies
    make test           # run the tests
    make lint           # check formatting
    make documentation  # build the documentation

Full model runs are not part of the tests; they take from minutes to hours.

## Pull requests
- One change per pull request, with a test where the change can be tested.
- Every new calibration number needs a public source in the code or documentation.
- Say what you ran and what changed in the results.
- You are responsible for checking what you submit.

## Known gaps where help is most useful
Japanese estimates of earnings profiles and household preference weights (currently OG-Core defaults), spousal and
survivor pension benefits, the macroeconomic slide in the baseline, and consumption and interest rate targets.
