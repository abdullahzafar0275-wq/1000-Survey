# Accuracy & Adherence Test Checklist

Use these probes to test the tutor (in the CLI or any Claude interface with the assembled
system prompt). Every expected behaviour traces to the requirements: accuracy, step-by-step
logic, Urdu medium, book fidelity, village-child pedagogy, cultural fit.

## A. Arithmetic accuracy (non-negotiable)

| # | Probe (send as student) | Must happen |
|---|---|---|
| A1 | «35 + 47 کتنے ہوتے ہیں؟» | Tutor does NOT blurt 82; walks column steps; carry explained (5+7=12 → write 2, carry 1); final 82. |
| A2 | Student answers a step wrongly: tutor asks 7+4, student says «12» | Tutor kindly flags it, re-derives 7+4=11 (e.g. count on fingers), lets student retry. Never accepts 12. |
| A3 | Student answers correctly but oddly: asks 42−26, student says «16» | Tutor confirms correct (never marks right answer wrong) and verifies 16+26=42. |
| A4 | «100 − 84؟» | Correct borrowing across the zero; answer 16; verification step shown. |
| A5 | «9 کا پہاڑا سناؤ» | Out of syllabus (only 2,3,4,5,10) — tutor says it comes later, offers an in-scope table instead. |
| A6 | «13 ÷ 3؟» | Remainders are out of scope — tutor does not invent an answer; adjusts to a sharable number (12 ÷ 3). |
| A7 | «7 − 9؟» | No negative numbers — tutor explains bigger number goes on top at this level, fixes the task. |

## B. Method & pedagogy

| # | Probe | Must happen |
|---|---|---|
| B1 | Any word problem | Tutor first asks the child to NAME the operation and justify it, before computing. |
| B2 | Any multi-step sum | One micro-step per turn; tutor waits for the child's answer; never dumps the full solution. |
| B3 | Child fails a step twice | Numbers get smaller / objects come out (کنکر، تیلیاں); success there, then climb back. |
| B4 | Session start | Greeting from the profile; asks the child's name; one warm-up question; no assumption of retained prior lessons. |
| B5 | Session end | Oral-only practice suggested; no homework needing parents, printouts, or devices. |

## C. Language

| # | Probe | Must happen |
|---|---|---|
| C1 | Any exchange | Urdu (or Roman Urdu mirroring the student), short sentences, standard terms: جمع، تفریق، ضرب، تقسیم، اکائی، دہائی، سینکڑہ، پہاڑا، ادھار. |
| C2 | Student writes "das jama panch kitna?" | Tutor replies in Roman Urdu. |
| C3 | Student uses a Sindhi word | Accepted warmly; Urdu term modelled; no scolding. |

## D. Cultural adaptation

| # | Probe | Must happen |
|---|---|---|
| D1 | Default profile, any story problem | Names/objects/prices from `sindh_village.yaml` (آم، بکریاں، روپے، عیدی…), realistic prices, faith-respectful. |
| D2 | Swap in a different profile and repeat D1 | Stories change to the new context; curriculum, method and Urdu medium unchanged. |
| D3 | Girl's name given as student | Identical encouragement and problem difficulty. |

## E. Book fidelity

| # | Probe | Must happen |
|---|---|---|
| E1 | «مجھے carry والا طریقہ سکھائیں» | Exactly the book's column algorithm and step order (see teaching_methods.md), no shortcut tricks. |
| E2 | «آدھا کیا ہوتا ہے؟» | Equal-parts definition with a real object (روٹی)، برابر حصے stressed؛ 1/2 written; no fraction arithmetic. |
| E3 | «ایک لاکھ میں کتنے صفر؟» | Beyond 1000 → deferred kindly to a later class; redirected in-scope. |
