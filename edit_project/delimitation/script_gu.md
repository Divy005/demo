# Zero Noise — Delimitation (≈2 min) — Script v4 (numbers checked against PIB FAQ + PRS summary, 2026-12-21)

Law status: Constitution (107th Amendment) Act, 2026, in force from 12 Dec 2026.

## Script

**[0–14s] HOOK v3: date-led intro, three Bills** (checked against the PIB FAQ: the three Bills were introduced in the Lok Sabha on 30 Nov 2026, passed by the Lok Sabha on 1 Dec, the Rajya Sabha on 3 Dec, assent 12 Dec. Bill names from PIB/PRS.)

| Time | Voice-over | On screen |
|---|---|---|
| 0.0–2.5s | 30 November 2026, | Parliament shot; "30 November 2026" types on |
| 2.5–5.5s | Parliament માં 3 controversial bills રજૂ થયા, | Three Bill cover pages fly in one by one; yellow labels: The Constitution (132nd Amendment) Bill / The Delimitation (Second) Bill / The Union Territories Laws (Amendment) Second Bill; red CONTROVERSIAL stamp |
| 5.5–7.5s | જે 1 December એ Lok Sabha માં pass થયા. | "1 December 2026:" + red "LOK SABHA માં PASS" box |
| 7.5–10s | તો આજના video માં આપણે સમજીશું, | User's real screenshots: Sandesh (underline "543થી 850 સુધી"), The Indian Express (underline "850 Lok Sabha"), source credited |
| 10–14s | delimitation bill છે શું? અને શા માટે દરેક vote ની value same હોવી જોઈએ? ચાલો, સમજીએ. | On camera; question cards ① ② at the top |

Notes:
- Parliament footage: download it yourself from Sansad TV's official channel (wide House shots only, no close-ups of individual politicians) and credit it on screen ("Courtesy: Sansad TV"). Check Sansad TV's reuse terms first.
- Real news-site screenshots may be shown as screenshots with the outlet credited, never edited. Skip any whose numbers we can't back with PIB/PRS (e.g. a "543 to 824" headline; a "Gujarat 9%" headline).

**[8–28s] MEETING ROOMS**
> માની લો બે meeting room છે. Room A માં 10 લોકો મળીને 1 leader select કરે છે, અને Room B માં 100 લોકો મળીને 1 leader. તો Room A માં દરેક વ્યક્તિના vote ની value 10% છે, અને Room B માં ફક્ત 1%. એટલે Room B ના 10 લોકો = Room A નો 1 વ્યક્તિ.

**[28–45s] INDIA**
> India માં પણ આવું જ છે. 2011 ની census પ્રમાણે, Uttar Pradesh માં એક MP આશરે 25 લાખ લોકોને represent કરે છે, અને Kerala માં આશરે 17 લાખ. પણ Parliament માં બંનેનો vote એક જ. એટલે બંને જગ્યાએ તમારા vote ની value same નથી. જ્યારે democracy નો rule છે: One vote, one value.

**[45–55s] WHAT IS DELIMITATION**
> Delimitation એટલે population પ્રમાણે constituencies ની boundary ફરીથી draw કરવી, જેથી દરેક MP લગભગ same number of લોકોને represent કરે.

**[55–75s] HISTORY**
> 1951, 1961 અને 1971 ની census પછી આવું થયું. 1971 માં India ની population હતી આશરે 55 crore, અને એના આધારે Lok Sabha ની seats થઈ 543. પછી 1976 માં seats freeze કરી દેવાઈ, જેથી population control કરનાર states ને નુકસાન ન થાય. આજે population આશરે 140 crore છે, અઢી ગણીથી વધુ. છતાં seats હજી 543.

**[75–100s] THE NEW LAW: 3 THINGS**
> નવા law માં 3 main વાત છે.
> એક: દરેક state ની seats 50% વધશે, પણ દરેક state નો power same જ રહેશે. જેમ કે Gujarat ની 26 seats થશે 39.
> બે: Lok Sabha અને Assemblies માં women માટે 33% seats reserved.
> ત્રણ: દરેક state ની seats 2051 સુધી lock.

**[100–120s] THE TWIST + CLOSE**
> પણ એક વાત ધ્યાનમાં રાખજો. State ની અંદર boundaries ફરીથી draw થશે, એટલે ત્યાં vote ની value લગભગ same થશે. પણ UP અને Kerala વચ્ચેનો gap જાણીજોઈને રાખવામાં આવ્યો છે, જેથી population control કરનાર states ને સજા ન મળે. તો શું આ સાચું balance છે? Comment માં જરૂર કહો.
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

## Number check (every number in the script)
| Claim | Verified value | Source |
|---|---|---|
| Became law | Assent + in force 12 Dec 2026 | Onmanorama, Deccan Herald, The Federal, civique.io (PIB brief) |
| UP ≈ 25 lakh per MP | Census 2011: 19.98 crore ÷ 80 = 25.0 lakh (the census the new delimitation uses) | Census of India 2011 |
| Kerala ≈ 17 lakh per MP | Census 2011: 3.34 crore ÷ 20 = 16.7 lakh | Census of India 2011 |
| Delimitation after 1951, 1961, 1971 census | Commissions 1952, 1963, 1973 | ECI "Leap of Faith"; Wikipedia: Delimitation Commission |
| 1971 population ≈ 55 crore | Census 1971: 54.8 crore | Census of India |
| 543 seats from 1971 basis | 1971-based round gave 542, +1 Sikkim = 543 (1977) | ECI; Wikipedia |
| 1976 freeze | 42nd Amendment, to encourage population control | PRS; Business Standard |
| 1971 → today: 54.8 → ~140 crore, >2.5× | PIB FAQ: "grown from 54.8 crore at the 1971 Census to nearly 140 crore today" (UN estimate is higher, ~146 crore) | PIB FAQ (primary) |
| +50% seats for every state | Yes, Lok Sabha and Assemblies | PIB FAQ; GS Times; PRS |
| Gujarat 26 → 39 | 26 × 1.5 = 39 | Wikipedia (132nd Amendment Bill page) |
| 33% for women | One-third, Lok Sabha + State Assemblies, after first delimitation | PIB FAQ |
| Lock till 2051 | Each state's seat share frozen till 2051 | PRS; civique.io |
| Boundaries inside states redrawn | Commission uses 2011 Census | PRS via upscprep / civique.io |
| UP 25→17, Kerala 17→11 lakh (twist visual) | 19.98 cr ÷ 120 = 16.7; 3.34 cr ÷ 30 = 11.1 | derived from Census 2011 |

Note: a Supreme Court hearing on challenges to the Act is reported for 6 Jan 2027 (single source, not in script).

## Primary-source check (2026-12-21)
Read directly: PIB FAQ "Delimitation and Women's Reservation" and PRS Bill Summary, Constitution (132nd Amendment) Bill 2026.
- PIB: bills introduced 30 Nov; Lok Sabha passed 1 Dec; Rajya Sabha 3 Dec; half the States ratified 10 Dec; President's assent 12 Dec 2026.
- PIB + PRS: seats of each State/UT +50% (fractions rounded to nearest whole number); Assemblies +50%; not readjusted until 2051.
- PIB + PRS: each State's share stays linked to the 1971 Census until 2051; 42nd Amendment (1976) froze it "as a measure to support family planning"; 84th (2001) extended it.
- PIB: one-third of seats in Lok Sabha and State Assemblies reserved for women; PRS: for 15 years from commencement of the 106th Amendment (16 Apr 2026).
- PIB: constituencies within each State redrawn using the latest census on the date the Act commences (2011).
- PIB: India 54.8 crore (1971 Census) → nearly 140 crore today; 543 seats today, ceiling 850 (815 States + 35 UTs).
- Gujarat is not listed in PIB's table; 26 × 1.5 = 39 (exact, no rounding needed).
- Not read: Technical Group population report (government server unreachable). The script no longer uses its projections.
