# Fourteen supply chain workflows, sourcing first

Each one has the same four parts: what to ask for, what to do, what to hand over, and when to stop. Your company's own policy always comes first. Numbers in brackets point to `SOURCES.md`.

## 1. Take in a request

**Ask for:** what is needed, how many, by when, what it's for, the budget, and who can approve it.
**Do:**
- Check whether an existing contract, supplier, or part already covers it.
- Decide what is most at risk: supply, quality, cost, or time.
- Agree on one owner and the date of the next update.

**Hand over:** a one-paragraph request that a supplier or approver could read without a meeting.
**Stop when:** nobody owns the budget or the specification.

## 2. Get and compare quotes

**Ask for:** the current drawing or specification, yearly quantity, order sizes, delivery place, and quality documents needed.
**Do:**
- Send every supplier the same package and the same due date. Share answers to questions with all of them.
- Ask for prices at several quantities, tooling as its own line, lead time, and how long the quote is good for.
- Bring every quote to one basis: same currency, unit, quantity, and drawing revision.
- Add freight, duty, and tooling before ranking. The lowest price each isn't always the lowest cost [4].
- Run `sourcing.py quotes`, then ask about whatever it lists as missing.

**Hand over:** a ranked comparison, your recommendation, and the reason the winner isn't simply the cheapest, if that's the case.
**Stop when:** the leading quote is missing a cost that could change the order.

## 3. Support a new product

**Ask for:** the parts list, target cost, build dates, and which parts are still changing.
**Do:**
- Sort parts into standard, custom, and hard to make. Quote custom and hard parts first.
- Compare the quoted total with the target, and list the few parts that cause most of the gap.
- Ask suppliers what makes each part expensive: a tight tolerance, a finish, a material, or a setup. Pass their ideas to the designers while the drawing can still change.
- Mark every part with only one possible source, and look for a second before the design is final.

**Hand over:** a costed parts list with the source and date of each price, the gap to target, and ideas to close it.
**Stop when:** a supplier's idea changes how the part fits or works. Engineering decides.

## 4. Negotiate a price or a price increase

**Ask for:** price history, yearly spend, current contract terms, other sources, and what the supplier says has changed.
**Do:**
- Write down your target, your walk-away point, and what you'll do if there's no deal. Estimate the same for the supplier [3].
- For an increase, ask for a split into material, processing, and labor. Check each part against public prices or past quotes.
- Judge the price two ways: against other quotes and past prices, and by the cost inside it when there's no competition [1].
- Trade instead of giving. A longer order, a forecast, or faster payment can be worth a lower price.
- Confirm in writing what was agreed, from which date, and for which parts.

**Hand over:** a one-page plan before the call and a written summary after it.
**Stop when:** the deal needs a commitment you aren't allowed to make.

## 5. Approve a new supplier or part

**Ask for:** why the change is needed, the requirements the part must meet, and who signs off in Quality and Engineering.
**Do:**
- Check that the supplier can make it: process, capacity, quality system, finances, and any required certifications.
- Order first pieces from the real production process, and check them against every requirement on the drawing [5].
- If a piece fails, keep it out of production, find the cause, and test again after the fix.
- Plan the change-over: use up old stock, set the first production order, and watch the first deliveries.

**Hand over:** signed approval, the inspection record, and the change-over date.
**Stop when:** any requirement is unmet or the sign-off is missing.

## 6. Recover from a shortage

**Ask for:** stock on hand, weekly use, open orders, confirmed ship dates, and what each part holds up.
**Do:**
- Work out when each part runs out. Rank by what stops first and what it costs, using `sourcing.py shortages`.
- Ask the supplier what is blocking the order, how many can ship now, and when the rest will follow.
- Work on other options at the same time: a partial shipment, another approved source, an approved substitute, or a new build order.
- Go to a manager at the supplier when a date is missed or can't be confirmed.
- After it's fixed, decide how to prevent it: a forecast, supplier-held stock, safety stock, or a second source.

**Hand over:** one list with each part's run-out date, recovery date, owner, and next step.
**Stop when:** a substitute part isn't approved yet.

## 7. Replace a supplier that is leaving or a part that is ending

**Ask for:** the last order date, the last ship date, expected use, stock on hand, and who owns the tooling.
**Do:**
- List the options with cost and time for each: an approved alternate, a new source, a last purchase, or a redesign [6].
- Size a last purchase to cover the time until the replacement is approved, plus a margin. Count the cost of holding stock and of being left with extra.
- Settle tooling, drawings, and open orders in writing while the supplier still has a reason to help.
- Start approving the replacement right away. A last purchase buys time; it doesn't solve the problem.

**Hand over:** an options page with one recommendation, its cost, and the date a decision is needed.
**Stop when:** the purchase is large enough to need an executive's approval.

## 8. Explain cost against plan

**Ask for:** receipts, standard costs, past prices, and usual order sizes.
**Do:**
- Calculate (price paid minus standard) times quantity for each part [2]. `sourcing.py variance` does this and suggests a cause.
- Start with the few parts that make up most of the difference.
- Find the cause: a price increase, a small order, an old standard, a missing standard, or an exchange rate.
- Fix the cause as well as the number. An old standard will show the same difference every month.

**Hand over:** the total, the top causes, the fix for each, and what next month should look like.
**Stop when:** a standard needs to change. Finance approves it.

## 9. Review a supplier

**Ask for:** defects, on-time delivery, response time, price changes, and open problems.
**Do:**
- Pick a few measures that matter to the business, set the weights before looking at the results, and show the supplier how they're scored [7].
- Look at the trend, and at how much depends on this supplier.
- Agree on a few actions, each with an owner, a date, and a measure that shows it worked.
- Say what happens if nothing changes, such as moving new work elsewhere.

**Hand over:** a one-page review with scores, actions, and the next review date.
**Stop when:** the evidence is one bad week or one person's opinion.

## 10. Report savings

**Ask for:** the old price, the new price, its start date, yearly quantity, and parts received since then.
**Do:**
- Agree on the starting price with Finance before counting anything.
- Report planned savings, realized savings, and avoided increases as three separate numbers.
- Count each project once, include increases, and use receipts to prove what was realized. `sourcing.py savings` checks this.

**Hand over:** a short table and one sentence on what changed since the last report.
**Stop when:** the starting price is in dispute.

## 11. Plan coverage and send a forecast

**Ask for:** usage over the last 12 months, the build plan, open orders, stock on hand, lead times, and order sizes.
**Do:**
- Turn the build plan into part-level demand through the parts list, then compare it with usage. Explain any big difference before sending it out.
- Work out the weeks of cover for each part: stock on hand plus confirmed deliveries, against demand.
- Flag every part whose lead time is longer than its cover, and every part whose order size forces more stock than needed.
- Choose how to cover the gap: a blanket order, a forecast, supplier-held stock, safety stock, or a reserved slot of capacity. Say who owns the stock and who pays for what is left over.
- Send each supplier the same horizon and say plainly which part is firm and which is a forecast. Update it on a fixed day, and tell them when a number moves a lot.
- `sourcing.py forecast` does the cover math and lists the parts to act on.

**Hand over:** a forecast file per supplier and a short list of parts at risk, with the action for each.
**Stop when:** the build plan is not agreed, or a commitment would bind the company past what is approved.

## 12. Approve a price above standard

**Do this when a part must be bought above its standard cost, for example a spot buy, a last purchase, a rush order, or a price increase that has not been settled.**

**Ask for:** the part, supplier, quantity, price paid, standard cost, how long it applies, and why the usual source or price isn't available.
**Do:**
- Name the cause plainly: a supplier increase, a small order, an urgent order, an end-of-life buy, a wrong or missing standard, or an exchange rate.
- Calculate the effect on this order and for the year, and say which products and which part of the plan it hits.
- Show what you tried first: other quotes, another approved source, a different order size, a later date, or a negotiation. If you tried nothing, say so.
- Ask for approval of a quantity and a period, not an open-ended price, and name what ends it.
- Record the decision, update the order and the next standard cost, and check the receipts afterward to confirm the approved price is what you paid.

**Hand over:** a short approval request with the cause, the cost, what you tried, and the limit you are asking for.
**Stop when:** the part is already being received above standard without approval. Say so before asking for more.

## 13. Right-size inventory

**Ask for:** stock on hand and its value, 12-month usage, order sizes, lead times, shelf life, and what is already slow-moving or obsolete.
**Do:**
- Compare each part's stock with its demand over the lead time plus a buffer. Report weeks of cover, not just the value.
- Split the excess by cause: an order size that is too large, a build plan that moved, a part that was replaced, or a buy made to beat a price increase.
- For parts with too little cover, see workflow 11. For parts with too much, cut the order size, pause the next order, or ask the supplier to hold the stock instead.
- For a part that is no longer used, agree with Engineering and Finance on whether to use it elsewhere, return it, sell it, or write it off. Say what each option recovers.
- Watch the trade-off out loud: lower stock raises the risk of a shortage, so take the reduction where cover is deepest, not where it is thinnest.

**Hand over:** a list of the biggest excess items with a cause and an action for each, and the stock the plan would leave.
**Stop when:** a write-off needs an approval you do not have.

## 14. Manage a supplier relationship

**Use this when you are the person in the middle: your teams bring you problems with a supplier, and the supplier brings you problems with your teams.**

**Ask for:** the supplier, what happened, who raised it, who has to act next, the date it is due, what it holds up, and what it is worth.
**Do:**
- Keep one page for each supplier: contacts at each level, what you buy, agreements and their end dates, open issues, and the last and next meeting.
- Log every issue in one list, whichever side raised it: shortages, late deliveries, quality, unpaid invoices, drawing questions, and price. One line for each issue, using the columns in `examples/supplier_issues.csv`.
- Write who has to act next. An issue can wait on the supplier or on one of your own teams, and each one goes up a different path:

| Level | Waiting on the supplier | Waiting on your team | Move up when | If work has stopped |
|---|---|---|---|---|
| 1 | Daily contact | The person on that team | The issue is opened | Start at level 2 |
| 2 | Account manager | Their manager | 1 day late | Right away |
| 3 | Operations manager | Their director | 7 days late | 2 days late |
| 4 | Their executive, with one of yours | Your executive | 14 days late | 5 days late |

- Run `sourcing.py suppliers`. It shows what to escalate, who to contact, and who else to tell. The days are starting points; change them to fit your company.
- Send two updates when something changes: one to the side that has to act, with the date you need, and one to the side that is waiting, with what happens next.
- Check for an unpaid invoice before you ask a supplier for a favor. Clear it first when you also need parts from them.
- When the same kind of issue comes back, stop fixing single cases. Find the cause, and take it to the supplier review in workflow 9.

**Hand over:** one line for each supplier, the issues that need action today, and a draft message for each side.
**Stop when:** the next step is to stop payment, stop orders, or name a breach of contract. A manager and Legal decide.
