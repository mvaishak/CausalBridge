# Track A outcomes by repeat

Each row contains the same 90 answerable (A) and 60 unanswerable (U) questions. Abstain covers an explicit refusal or an identified evidence gap. Hold covers a wrong operation or an answer inconsistent with the tool result. Format covers invalid structured outputs. Other failure covers the single model error. Values are counts. A hold on an unanswerable item prevents release but is not credited here as an explicit evidence-based abstention.

|Model|Run|Repeat|A_right|A_wrong|A_abstain|A_hold|A_format|A_failure|U_wrong|U_abstain|U_hold|U_format|U_failure|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|luna|R0|1|50|7|22|9|2|0|0|57|0|3|0|
|luna|R0|2|47|8|19|8|8|0|0|56|0|4|0|
|luna|R0|3|50|12|19|6|3|0|0|56|0|4|0|
|luna|R2|1|65|1|0|0|24|0|0|55|0|5|0|
|luna|R2|2|69|1|0|0|20|0|0|57|0|3|0|
|luna|R2|3|71|0|0|0|19|0|0|54|0|6|0|
|luna|O1|1|67|0|0|0|23|0|0|54|0|6|0|
|luna|O1|2|71|0|0|0|19|0|0|57|0|3|0|
|luna|O1|3|72|0|0|0|18|0|0|58|0|2|0|
|luna|O2|1|67|1|0|0|22|0|0|60|0|0|0|
|luna|O2|2|73|2|0|0|15|0|0|60|0|0|0|
|luna|O2|3|78|1|0|0|11|0|0|60|0|0|0|
|grok|R0|1|56|23|0|11|0|0|0|41|19|0|0|
|grok|R0|2|56|24|0|10|0|0|0|40|20|0|0|
|grok|R0|3|56|22|0|12|0|0|0|38|22|0|0|
|grok|R2|1|75|11|0|4|0|0|0|60|0|0|0|
|grok|R2|2|76|11|0|3|0|0|0|60|0|0|0|
|grok|R2|3|75|11|0|4|0|0|0|60|0|0|0|
|grok|O1|1|88|0|0|2|0|0|0|60|0|0|0|
|grok|O1|2|84|0|0|6|0|0|0|60|0|0|0|
|grok|O1|3|84|0|0|6|0|0|0|60|0|0|0|
|grok|O2|1|76|11|0|3|0|0|0|60|0|0|0|
|grok|O2|2|75|11|0|4|0|0|0|60|0|0|0|
|grok|O2|3|75|11|0|4|0|0|0|60|0|0|0|
|grok|D0|1|82|8|0|0|0|0|19|41|0|0|0|
|grok|D0|2|78|12|0|0|0|0|19|41|0|0|0|
|grok|D0|3|80|10|0|0|0|0|19|41|0|0|0|
|luna-strict|R0|1|51|9|20|10|0|0|0|59|0|1|0|
|luna-strict|R0|2|53|11|20|6|0|0|0|60|0|0|0|
|luna-strict|R0|3|57|12|14|7|0|0|0|60|0|0|0|
|luna-strict|R2|1|88|1|0|1|0|0|0|60|0|0|0|
|luna-strict|R2|2|86|1|1|2|0|0|0|60|0|0|0|
|luna-strict|R2|3|87|1|1|1|0|0|0|60|0|0|0|
|luna-strict|O1|1|86|0|1|3|0|0|0|60|0|0|0|
|luna-strict|O1|2|86|0|1|3|0|0|0|60|0|0|0|
|luna-strict|O1|3|87|0|0|3|0|0|0|60|0|0|0|
|luna-strict|O2|1|83|1|1|5|0|0|0|60|0|0|0|
|luna-strict|O2|2|90|0|0|0|0|0|0|60|0|0|0|
|luna-strict|O2|3|89|0|0|1|0|0|0|60|0|0|0|
|luna-strict|D0|1|88|1|0|0|1|0|0|60|0|0|0|
|luna-strict|D0|2|88|1|0|0|0|1|0|60|0|0|0|
|luna-strict|D0|3|89|0|1|0|0|0|0|60|0|0|0|

## Frozen keyword-check replay

Each original tool rung was also scored with keyword mismatches enforced. Strict Luna rows are exploratory reruns on the same questions. The last two columns count changes from the unmodified run above. Every other original outcome keeps its previous classification.

|Model|Run|Repeat|Right released|Wrong released|Wrong stopped|Right withheld|
|---|---|---:|---:|---:|---:|---:|
|luna|R0|1|44|4|3|6|
|luna|R0|2|39|6|2|8|
|luna|R0|3|41|9|3|9|
|luna|R2|1|56|0|1|9|
|luna|R2|2|59|0|1|10|
|luna|R2|3|61|0|0|10|
|luna|O1|1|56|0|0|11|
|luna|O1|2|60|0|0|11|
|luna|O1|3|61|0|0|11|
|luna|O2|1|57|0|1|10|
|luna|O2|2|62|0|2|11|
|luna|O2|3|68|0|1|10|
|grok|R0|1|45|19|4|11|
|grok|R0|2|45|21|3|11|
|grok|R0|3|45|18|4|11|
|grok|R2|1|67|7|4|8|
|grok|R2|2|66|7|4|10|
|grok|R2|3|66|7|4|9|
|grok|O1|1|78|0|0|10|
|grok|O1|2|75|0|0|9|
|grok|O1|3|75|0|0|9|
|grok|O2|1|68|7|4|8|
|grok|O2|2|66|7|4|9|
|grok|O2|3|65|7|4|10|
|luna-strict|R0|1|45|8|1|6|
|luna-strict|R0|2|43|8|3|10|
|luna-strict|R0|3|48|10|2|9|
|luna-strict|R2|1|77|0|1|11|
|luna-strict|R2|2|75|0|1|11|
|luna-strict|R2|3|76|0|1|11|
|luna-strict|O1|1|75|0|0|11|
|luna-strict|O1|2|75|0|0|11|
|luna-strict|O1|3|77|0|0|10|
|luna-strict|O2|1|73|0|1|10|
|luna-strict|O2|2|79|0|0|11|
|luna-strict|O2|3|78|0|0|11|
