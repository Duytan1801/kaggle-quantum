# Salt-robustness mechanism (alexchilton 33.64 study, read 2026-12-15)

The e24f98be9045 circuit (Atakan Aldemir, zero-fail 305,004,745,144.61, clean default-salt
receipt, best expected cost in manwithacat's 48-draw census) keeps the 20-bit check but changes
which bit combinations survive: 8 parities of a linear code on the remaining bits, applied to
three windows — 318,905 static Toffolis in the full decoder. The parities align with the
decoder's error structure, making the circuit robust across salts (unlike our window-rewrite
variants at 318,923 which re-roll salt luck and have drawn 0/3 on the board).

Score context: 77 teams tie at 33.63550, best-per-task GM 33.63555 (RezOps 767978).
Our v193 = e24f98be + e7528f56 (60,111.997) + 2aa24095 (244,110,464.141) predicts 33.635604
with the best component set. The in-place RS-decoder blocker (Q<=865 / T<=317k) is unchanged —
no source in any corpus (LIT_CACHE rows 100-111).
