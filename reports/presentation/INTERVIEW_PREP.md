# Interview and Viva Preparation

Learn the *reasoning*, not the numbers. If you understand why each step was done, you can rebuild every
figure from the dashboard during an interview.

## 30-second introduction

> "I analysed two years of sales data for Nassau Candy, a confectionery distributor, to find which products
> actually make money. After validating every record, I found that five chocolate bars generate about 95% of
> gross profit. The best-selling bar isn't the most profitable one. Because prices never changed, every
> movement in margin came from the product mix, not from price. I built a reproducible Python and SQL pipeline
> with 83 tests and a 10-page Streamlit dashboard with a what-if simulator. My recommendations are to review
> one critically low-margin product, negotiate the cost of another and reduce dependence on the chocolate range."

## The explanation framework

**Business problem → Data → Methodology → Findings → Recommendations → Business impact → Limitations**

1. **Problem.** Revenue hides profitability. Management needs to know which products and divisions create gross profit.
2. **Data.** 10,194 rows, 15 products and 3 divisions over 2 years. Be ready to explain the four data issues: duplicates, ship dates, Order ID and the division conflict.
3. **Methodology.** Validate before analysing. Use weighted KPIs, Pareto/HHI and the mix-rate decomposition. Keep one library that serves the notebooks, dashboard and SQL checks.
4. **Findings.** Concentration in chocolate; the revenue leader is not the profit leader; Kazookles is a margin risk; margin movement is all mix.
5. **Recommendations.** Protect, Improve, Develop, Review and Diversify, each with an evidence-strength grade.
6. **Impact.** Sized as margin gap values: upper bounds, assuming unchanged volume.
7. **Limitations.** Gross profit only, no price variation, small samples for Sugar, logistics out of scope.

## Questions you should be able to answer, and how to think about them

| Question | How to reason (do not memorise a script) |
|---|---|
| Why not average the product margins? | A simple average gives Fun Dip (12.00 of revenue) the same weight as a 28,000-revenue bar. The company margin is total gross profit ÷ total revenue. Show the weighted vs unweighted chart. |
| Why keep the possible duplicates? | Nothing in the data proves they are errors. Removing them assumes something not shown. You tested both ways and the conclusions didn't change. |
| Why is product margin volatility zero? | Each product has one price and one unit cost, so its margin is the same in every month. |
| Then why does the company margin move? | Mix: when more of a high-margin product is sold, the average rises. Explain the mix and rate formulas and why they sum exactly. |
| Is there an 80/20 rule? | You tested it: 5 of 15 products (33%) give 95% of profit. It is more concentrated than 80/20 at the top, but driven by a product family. |
| What is HHI and why use it? | The sum of squared shares. 1/HHI is the "effective number" of equal products. You use it for dependency, not for antitrust. |
| Can you say a price rise is safe? | No. There is no price variation, so elasticity is unknown. The simulator shows how much volume could fall before gross profit is lost. |
| Why not use machine learning or hypothesis tests? | n = 15 products and the economics are fixed. Tests on transaction rows would give false precision. Descriptive and scenario analysis fit this data better. |
| Is this net profit? | No. It is gross profit: sales minus manufacturing cost. Freight, selling and overhead costs are missing. |
| Why are shipping routes not analysed? | Ship dates are 2.5–4.5 years after order dates, and there are no routes or freight costs. Any metric would be meaningless. You documented this as a scope decision. |
| How do you know the numbers are right? | Rows reconcile, SQL matches Python, 83 tests pass, and every number in the reports is traced automatically to the pipeline outputs. |
| What would you do with more data? | Operating costs to get contribution margin; price tests for elasticity; inventory data to separate demand from availability. |

## Comprehension self-check

1. Compute gross margin, GP per unit and price-to-cost ratio for a product that sells 4 units for 13.00 at a cost of 12.00.
2. If Product A (70% margin) gains 2 pp of revenue share from Product B (50% margin) and prices don't change, what happens to the company margin?
3. Why does a 10% price rise let Kazookles lose far more volume than a chocolate bar before its gross profit falls?
4. Which dashboard filter changes the denominator of "share" columns, and which columns always use the whole company?
5. Name two things that would have to be true before recommending that a product be discontinued.

*Answers: (1) 7.69%, 0.25, 1.08×. (2) It rises by about 0.4 pp, all mix. (3) Its unit gross profit is tiny, so a price rise multiplies it. (4) Any filter: "share" uses the selection; "of company" columns use the whole company. (5) For example, fixed and variable costs are understood, and the product has no cross-selling or strategic role, plus any contract or inventory commitments are covered.*
