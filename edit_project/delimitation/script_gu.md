# Zero Noise — ડીલિમિટેશન (≈2 મિનિટ) — Script v2 (Divy's structure, polished)

Law status (checked 2026-12-20): Constitution (107th Amendment) Act, 2026, in force from 12 Dec 2026.

## Script

**[0–8s] HOOK** (B-roll: newspaper clippings + news headlines, fast cuts)
> ડીલિમિટેશન બિલ હવે કાયદો બની ગયો છે. પણ ડીલિમિટેશન ખરેખર છે શું? અને એનાથી તમારા વોટ પર શું ફરક પડશે? ચાલો, સરળ ભાષામાં સમજીએ.

**[8–28s] EXAMPLE: two meeting rooms**
> માની લો બે મીટિંગ રૂમ છે. રૂમ A માં 10 લોકો મળીને 1 લીડર પસંદ કરે છે, અને રૂમ B માં 100 લોકો મળીને 1 લીડર. તો રૂમ A માં દરેક વ્યક્તિના વોટની તાકાત 10% છે, અને રૂમ B માં ફક્ત 1%. એટલે કે રૂમ B ના 10 લોકો = રૂમ A નો 1 વ્યક્તિ.

**[28–45s] INDIA**
> ભારતમાં પણ આવું જ છે. ઉત્તર પ્રદેશમાં એક MP આશરે 30 લાખ લોકોને રજૂ કરે છે, અને કેરળમાં આશરે 18 લાખ. પણ સંસદમાં બંનેનો વોટ એક જ. એટલે બંને જગ્યાએ તમારા વોટની કિંમત સરખી નથી. જ્યારે લોકશાહીનો નિયમ છે: One vote, one value.

**[45–55s] WHAT IS DELIMITATION**
> ડીલિમિટેશન એટલે વસ્તી પ્રમાણે મતવિસ્તારોની સીમા ફરીથી દોરવી, જેથી દરેક MP લગભગ સરખા લોકોને રજૂ કરે.

**[55–75s] HISTORY**
> 1951, 1961 અને 1971ની વસ્તી ગણતરી પછી આવું થયું. 1971માં ભારતની વસ્તી હતી આશરે 55 કરોડ, અને લોકસભામાં 543 સીટ. પછી 1976માં સીટ ફ્રીઝ કરી દેવાઈ, જેથી વસ્તી નિયંત્રણ કરનાર રાજ્યોને નુકસાન ન થાય. આજે વસ્તી આશરે 145 કરોડ છે, અઢી ગણીથી વધુ. છતાં સીટ હજી 543.

**[75–100s] THE NEW LAW: 3 THINGS**
> નવા કાયદામાં 3 મુખ્ય વાત છે.
> એક: દરેક રાજ્યની સીટ 50% વધશે, પણ દરેક રાજ્યનો હિસ્સો એટલો જ રહેશે. જેમ કે ગુજરાતની 26 સીટ થશે 39.
> બે: લોકસભા અને વિધાનસભામાં મહિલાઓ માટે 33% સીટ અનામત.
> ત્રણ: રાજ્યોની સીટ સંખ્યા 2051 સુધી લૉક.

**[100–120s] THE TWIST + CLOSE**
> પણ એક વાત ધ્યાનમાં રાખજો. રાજ્યની અંદર સીમાઓ ફરીથી દોરાશે, એટલે ત્યાં વોટની કિંમત લગભગ સરખી થશે. પણ UP અને કેરળ વચ્ચેનો ફરક જાણીજોઈને રાખવામાં આવ્યો છે, જેથી વસ્તી નિયંત્રણ કરનાર રાજ્યો સજા ન ભોગવે. તો શું આ યોગ્ય સંતુલન છે? કોમેન્ટમાં જરૂર કહો.
> This is Divy on Zero Noise.

## Animation / B-roll cues
| Part | Visual |
|---|---|
| Hook | Recreated headline cards + newspaper-style clippings (our own layouts, source credited) |
| Meeting rooms | Two rooms: 10 dots vs 100 dots, one highlighted "leader" each; "10%" vs "1%"; 10 dots of B merge = 1 dot of A |
| India | Kerala (coral) vs UP (blue) silhouettes with dot fill; "18 લાખ" vs "30 લાખ"; "1 vote = 1 value" |
| Delimitation | A state map with constituency lines being redrawn |
| History | `Hook` scene from anim_d.py: 1971 → આજે, 55 → 145 crore dots, "હજી પણ 543" |
| 3 things | Step counter ①②③; Gujarat 26 → 39; 33% seat highlight in the seat chart; lock icon "2051" |
| Twist | Bars: UP 30 → 20 lakh, Kerala 18 → 12 lakh per MP (ratio unchanged) |

## Fact notes (changes from the raw draft)
- "150 crore" → **about 145 crore** (UN estimate for 2025–26 ≈ 146 crore). 55 → 145 is **more than 2.5×**, not 3×.
- "28 lakh" → **about 30 lakh** for UP (projected ≈ 24 crore ÷ 80 seats); Kerala ≈ 3.6 crore ÷ 20 = **18 lakh**. On 2011 Census numbers it was 25 vs 17 lakh.
- "Every 10 years until 1973" → delimitation followed the **1951, 1961 and 1971 censuses**; seats frozen in **1976** (42nd Amendment), extended in 2001 (84th).
- "2052" → **2051**.
- "Boundary lock" → what is locked till 2051 is **each state's number of seats** (its share); boundaries inside a state are redrawn by the commission (2011 Census).
- Ending "one vote = one value": the law does **not** fully achieve this between states. A uniform 50% increase keeps the UP–Kerala gap on purpose. Inside a state it moves toward equal value. The script says this honestly instead of claiming one vote = one value.
