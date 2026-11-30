# MiniOS Final Report Guide

The report must be no more than 6 pages. Use actual outputs from the final code and experiments. Do not invent measurements or conclusions.

## Required content
1. **One-page design summary**
   - Module overview
   - Main data structures
   - One architecture diagram or table
2. **M5 Linux experiment**
   - Answer in at most 8 lines:
     - Which group had more non-voluntary context switches and why?
     - What effect did `nice` have?
     - One way Linux scheduling differs from the Round Robin model.
   - Include methodology and real measurements.
3. **M6 plots and recommendation**
   - Waiting time per algorithm/workload with mean and 95% confidence interval.
   - RR quantum versus waiting time and context switches.
   - One additional plot with a reason for choosing it.
   - One recommended policy per workload, supported by numbers.
   - State one trade-off, e.g. low average waiting time versus starvation risk.
4. **Secret workload**
   - After instructor releases `secret.csv`, run `load secret.csv`, execute all algorithms, and include the results table and interpretation.
   - Do not tune algorithms to this file; the viva includes another unseen workload.
5. **Change-request note**
   - What A and B requested.
   - What changed.
   - Number of lines touched.
6. **Contribution statement**
   - Who wrote which module.
   - Signed by every member.

## Suggested six-page allocation
- Page 1: design summary and architecture
- Page 2: implementation and test strategy
- Page 3: M5 experiment and short answers
- Page 4: M6 plots and results
- Page 5: workload recommendations and secret workload
- Page 6: change requests, limitations, contribution statement

Adjust to fit actual evidence. Do not pad the report with generic OS definitions.
