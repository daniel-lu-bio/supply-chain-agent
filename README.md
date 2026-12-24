# Supply chain agent

Sourcing-first planning, from forecast to purchase order. An AI agent for the everyday work: planning coverage, comparing quotes, recovering from shortages, explaining costs, and reporting savings. The AI reads, asks, and drafts. A small Python program does the math, so the numbers come out the same every time.

I'm a sourcing engineer, and I built this as a personal project to show how I'd set up an agent for the job. Every supplier, part, and price here is made up.

## What it catches

This comparison has six suppliers quoting the same bracket:

```text
$ python3 sourcing.py quotes examples/quotes.csv --qty 500 --rev B --fx CNY=7.10

6 suppliers can be compared at 500 pieces

#  Supplier          Price each  With freight, duty  Tooling  First year  Lead time  Cost complete
-  ----------------  ----------  ------------------  -------  ----------  ---------  -------------
1  Birch Precision   $3.52       $3.52               $0       $1,761      6 weeks    NO
2  Cedar Metalworks  $3.60       $3.75               $0       $1,875      5 weeks    yes
3  Elm Fabrication   $3.95       $4.07               $0       $2,035      4 weeks    yes
4  Alder Machining   $4.20       $4.30               $0       $2,150      4 weeks    yes
5  Fir Tool & Die    $3.20       $3.30               $600     $2,250      ask        yes
6  Dogwood Parts     $4.60       $4.70               $0       $2,350      4 weeks    yes

Check before you decide:
- Birch Precision looks cheapest, but its cost is not complete. Do not award yet.
- Birch Precision: did not give freight, duty. Ask before choosing.
- Elm Fabrication: used the 2027-01-05 quote, not the older one.
- Counted as one supplier: Fir Tool & Die / Fir Tool and Die, Inc. (confirm they are the same company).
- Fir Tool & Die: did not give lead time. Ask before choosing.
- Grove Stamping: quoted drawing revision A, not B. Left out; ask for a new quote.
```

Fir has the lowest price each of the six, but its tooling puts it fifth. Birch looks cheapest, but it didn't give freight or duty. The program says so instead of guessing.

## What's inside

| File | What it does |
|---|---|
| `AGENT.md` | Instructions to paste into Claude, ChatGPT, or Copilot |
| `workflows.md` | Thirteen workflows, from taking in a request to right-sizing inventory |
| `sourcing.py` | Five checks: quotes, cost variance, shortages, savings, and coverage |
| `examples/` | Made-up data to try them on |
| `tests/` | Tests for the math, and a test you can give the AI |
| `SOURCES.md` | Where the practices come from |

## Try it

You need Python 3.9 or later and nothing else.

```bash
python3 sourcing.py shortages examples/shortages.csv --today 2027-01-04
python3 sourcing.py variance examples/receipts.csv
python3 sourcing.py savings examples/savings.csv
python3 -m unittest discover tests
```

To set up the agent, paste `AGENT.md` into its instructions and add `workflows.md` as a knowledge file. Then run the test in `tests/agent-test.md`.

## Design choices

- **AI for language, code for math.** An AI model can misread a pack price or a currency. The program applies the same rules every time.
- **A blank is a question.** Missing freight, duty, tooling, or lead time is listed for follow-up, never filled in.
- **One basis for every quote.** Same quantity, currency, unit, and drawing revision, with older quotes and repeated suppliers removed.
- **Savings stay honest.** Planned, realized, and avoided amounts are never added together.

## Limits

It works from files you give it and doesn't connect to a purchasing system. The likely cause of a cost variance is a starting point, not a finding. Check your company's rules before you put its data into any AI tool.

Built with help from Claude.
