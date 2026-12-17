# 역사 모드 연도별 F1 달력(2010~2025, 실제 GP 순서) → data/history.json "cal"
# 키는 template의 F1CIR(2026 F1TR 24개 + 옛 서킷)
import json
C = {
2010:'bhr aus mal chn esp mon tur can val gbr ger_h hun bel ita sgp jpn kor bra abu',
2011:'aus mal chn tur esp mon can val gbr ger_n hun bel ita sgp jpn kor ind abu bra',
2012:'aus mal chn bhr esp mon can val gbr ger_h hun bel ita sgp jpn kor ind abu usa bra',
2013:'aus mal chn bhr esp mon can gbr ger_n hun bel ita sgp kor jpn ind abu usa bra',
2014:'aus mal bhr chn esp mon can aut gbr ger_h hun bel ita sgp jpn rus usa bra abu',
2015:'aus mal chn bhr esp mon can aut gbr hun bel ita sgp jpn rus usa mex bra abu',
2016:'aus bhr chn rus esp mon can eur aut gbr hun ger_h bel ita sgp mal jpn usa mex bra abu',
2017:'aus chn bhr rus esp mon can aze aut gbr hun bel ita sgp mal jpn usa mex bra abu',
2018:'aus bhr chn aze esp mon can fra aut gbr ger_h hun bel ita sgp rus jpn usa mex bra abu',
2019:'aus bhr chn aze esp mon can fra aut gbr ger_h hun bel ita sgp rus jpn mex usa bra abu',
2020:'aut sty hun gbr g70 esp bel ita tus rus eif por emi tur bhr skh abu',
2021:'bhr emi por esp mon aze fra sty aut gbr hun bel ned ita rus tur usa mxc sao qat sau abu',
2022:'bhr sau aus emi mia esp mon aze can gbr aut fra hun bel ned ita sgp jpn usa mxc sao abu',
2023:'bhr sau aus aze mia mon esp can aut gbr hun bel ned ita sgp jpn qat usa mxc sao lv abu',
2024:'bhr sau aus jpn chn mia emi mon can esp aut gbr hun bel ned ita aze sgp usa mxc sao lv qat abu',
2025:'aus chn jpn bhr sau mia emi mon esp can aut gbr bel hun ned ita aze sgp usa mxc sao lv qat abu',
}
p = 'data/history.json'
h = json.load(open(p))
h['cal'] = {str(y): s.split() for y, s in C.items()}
json.dump(h, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print({y: len(s.split()) for y, s in C.items()})
