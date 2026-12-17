import re,unicodedata,json,sys
def norm(n):return unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().replace('.','').strip()
K=json.load(open('/home/user/karttowc.github.io/tools/hist_src/keys.json'))
FK={'Pastor Maldonado':'h_maldonado','Sergio Perez':'d21','Jules Bianchi':'h_bianchi','Giedo van der Garde':'h_vandergarde','Charles Pic':'h_pic',"Jerome d'Ambrosio":'h_dambrosio',
'Romain Grosjean':'h_grosjean','Marcus Ericsson':'h_ericsson','Esteban Gutierrez':'h_gutierrez','Max Chilton':'h_chilton','Felipe Nasr':'h_nasr','Jolyon Palmer':'h_palmer',
'Stoffel Vandoorne':'h_vandoorne','Sergey Sirotkin':'h_sirotkin','Rio Haryanto':'h_haryanto','Pierre Gasly':'d11','Antonio Giovinazzi':'h_giovinazzi','Roberto Merhi':'h_merhi',
'Valtteri Bottas':'d22','Daniil Kvyat':'h_kvyat','Carlos Sainz Jr':'d16','Esteban Ocon':'d17','Charles Leclerc':'d03','Alexander Albon':'d15','Nyck de Vries':'h_devries',
'George Russell':'d05','Nikita Mazepin':'h_mazepin','Nicholas Latifi':'h_latifi','Lando Norris':'d07','Guanyu Zhou':'b03','Mick Schumacher':'h_schumacher','Yuki Tsunoda':'b01',
'Liam Lawson':'d13','Oscar Piastri':'d08','Logan Sargeant':'h_sargeant','Jack Doohan':'b02','Oliver Bearman':'d18','Isack Hadjar':'d02','Franco Colapinto':'d12',
'Gabriel Bortoleto':'d20','Andrea Kimi Antonelli':'d06','Arvid Lindblad':'d14'}
# 2026 하부리그 실제 선수(JR_REAL)와 같은 이름·생년
JR={'Rafael Camara':('라파엘 카마라',2005),'Joshua Durksen':('조슈아 뒤르크센',2003),'Noel Leon':('노엘 레온',2004),'Nikola Tsolov':('니콜라 촐로프',2006),'Dino Beganovic':('디노 베가노비치',2004),
'Roman Bilinski':('로만 빌린스키',2004),'Gabriele Mini':('가브리엘레 미니',2005),'Oliver Goethe':('올리버 괴테',2004),'Sebastian Montoya':('세바스티안 몬토야',2005),'Mari Boya':('마리 보야',2004),
'Martinius Stenshorne':('마르티니우스 스텐쇼르네',2006),'Alex Dunne':('알렉산더 던',2005),'Kush Maini':('쿠시 마이니',2000),'Tasanapol Inthraphuvasak':('타사나폴 인트라푸바삭',2005),
'Laurens van Hoepen':('로런스 판호펜',2005),'Theophile Nael':('테오필 나엘',2007),'Noah Strmsted':('노아 스트룀스테드',2007),'Tuukka Taponen':('투카 타포넨',2006),'Alessandro Giusti':('알레산드로 주스티',2006)}
KO={'Aaro Vainio':'아로 바이니오','Adrian Quaife-Hobbs':'에이드리언 퀘이프홉스','Alessio Lorandi':'알레시오 로란디','Alex Fontana':'알렉스 폰타나','Alex Lynn':'알렉스 린','Alex Palou':'알렉스 팔로우','Alex Peroni':'알렉스 페로니',
'Alexander Rossi':'알렉산더 로시','Alexander Sims':'알렉산더 심스','Alexander Smolyar':'알렉산드르 스몰랴르','Alfonso Celis Jr':'알폰소 셀리스 주니어','Andre Negrao':'안드레 네그랑','Andrea Caldarelli':'안드레아 칼다렐리',
'Anthoine Hubert':'앙투안 위베르','Antonio Felix da Costa':'안토니우 펠릭스 다코스타','Antonio Fuoco':'안토니오 푸오코','Arjun Maini':'아르준 마이니','Artem Markelov':'아르툠 마르켈로프','Arthur Leclerc':'아르튀르 르끌레르',
'Arthur Pic':'아르튀르 픽','Ayumu Iwasa':'아유무 이와사','Caio Collet':'카이우 콜레','Callum Ilott':'캘럼 아일럿','Callum Voisin':'캘럼 보이신','Christian Lundgaard':'크리스티안 룬고르','Christian Mansell':'크리스천 맨셀',
'Christian Vietoris':'크리스티안 피에토리스','Clement Novalak':'클레망 노발락','Conor Daly':'코너 데일리','Dan Ticktum':'댄 틱텀','Dani Clos':'다니 클로스','Daniel Abt':'다니엘 아프트','Daniel Morad':'대니얼 모라드',
'David Beckmann':'다비트 베크만','David Fumanelli':'다비드 푸마넬리','David Schumacher':'다비트 슈마허','Davide Valsecchi':'다비데 발세키','Dean Smith':'딘 스미스','Dean Stoneman':'딘 스톤먼','Dennis Hauger':'데니스 하우게르',
'Dino Zamparelli':'디노 잠파렐리','Dorian Boccolacci':'도리안 보콜라치','Emil Bernstorff':'에밀 베른스토르프','Enzo Fittipaldi':'엔조 피티팔디','Fabio Leimer':'파비오 라이머','Facu Regalia':'파쿠 레갈리아',
'Felipe Drugovich':'펠리페 드루고비치','Frederik Vesti':'프레데리크 베스티','Giuliano Alesi':'줄리아노 알레시','Jack Aitken':'잭 에이트컨','Jack Harvey':'잭 하비','Jak Crawford':'잭 크로퍼드','Jake Dennis':'제이크 데니스',
'Jake Hughes':'제이크 휴스','James Calado':'제임스 칼라도','James Jakes':'제임스 제이크스','Jann Mardenborough':'잰 마든버러','Jehan Daruvala':'제한 다루발라','Jimmy Eriksson':'지미 에릭손','Johnny Cecotto Jr':'조니 세코토 주니어',
'Jon Lancaster':'존 랭커스터','Jonny Edgar':'조니 에드거','Jordan King':'조던 킹','Juan Manuel Correa':'후안 마누엘 코레아','Julian Leal':'훌리안 레알','Juri Vips':'유리 빕스','Kevin Ceccon':'케빈 체코ン',
'Kevin Jorg':'케빈 외르크','Kevin Korjus':'케빈 코르유스','Leonardo Fornaroli':'레오나르도 포르나롤리','Leonardo Pulcini':'레오나르도 풀치니','Lewis Williamson':'루이스 윌리엄슨','Lirim Zendeli':'리림 첸델리',
'Louis Deletraz':'루이 델레트라즈','Luca Filippi':'루카 필리피','Luca Ghiotto':'루카 기오토','Luiz Razia':'루이스 하지아','Luke Browning':'루크 브라우닝','Marco Srensen':'마르코 쇠렌센','Marcus Armstrong':'마커스 암스트롱',
'Marlon Stockinger':'말론 스토킹어','Marvin Kirchhofer':'마르빈 키르히회퍼','Matheo Tuscher':'마테오 투셔','Matias Laine':'마티아스 라이네','Matt Parry':'맷 패리','Max Fewtrell':'맥스 퓨트럴','Michael Christensen':'미카엘 크리스텐센',
'Miki Monras':'미키 몬라스','Mirko Bortolotti':'미르코 보르톨로티','Mitch Evans':'미치 에번스','Nathanael Berthon':'나타나엘 베르통','Nick Yelloly':'닉 옐롤리','Nico Muller':'니코 뮐러','Nigel Melker':'니걸 멜커르',
'Niko Kari':'니코 카리','Nirei Fukuzumi':'니레이 후쿠즈미','Nobuharu Matsushita':'노부하루 마쓰시타','Norman Nato':'노르만 나토','Oliver Rowland':'올리버 롤런드','Oliver Turvey':'올리버 터비','Olli Caldwell':'올리 콜드웰',
'Patric Niederhauser':'파트리크 니더하우저','Paul Aron':'파울 아론','Pedro Piquet':'페드루 피케','Pepe Marti':'페페 마르티','Raffaele Marciello':'라파엘레 마르치엘로','Ralph Boschung':'랄프 보슝','Richard Verschoor':'리하르트 페르스호르',
'Richie Stanaway':'리치 스태너웨이','Robert Shwartzman':'로베르트 시바르츠만','Robert Visoiu':'로베르트 비쇼이우','Robert Wickens':'로버트 위컨스','Roman Stanek':'로만 스타네크','Ryan Tveter':'라이언 트베터','Sam Bird':'샘 버드',
'Sami Meguetounif':'사미 메게투니프','Santino Ferrucci':'산티노 페루치','Sergio Sette Camara':'세르지우 세치 카마라','Stefano Coletti':'스테파노 콜레티','Stephane Richelmi':'스테판 리셸미','Tamas Pal Kiss':'터마시 팔 키시',
'Taylor Barnard':'테일러 바너드','Theo Pourchaire':'테오 푸르셰르','Tim Tramnitz':'팀 트람니츠','Tio Ellinas':'티오 엘리나스','Tom Dillmann':'톰 딜만','Victor Martins':'빅토르 마르탱','Zak O\'Sullivan':'잭 오설리번','Zane Maloney':'제인 멀로니'}
KO['Kevin Ceccon']='케빈 체콘'
exec(open('/home/user/karttowc.github.io/tools/hist_src/ko2.py').read())
KO.update(KO2);FK.update(FK2)
# 2026 하부리그 실제 선수(JR_REAL) 생년: 같은 한국어 이름이면 2026에 그대로 이어짐
tp=open('/home/user/karttowc.github.io/src/template.html').read();jb=tp[tp.index('const JR_REAL='):];jb=jb[:jb.index('};')]
JRBY={m.group(1):int(m.group(2)) for m in re.finditer(r"\['([^']+)','[A-Z]{3}',(\d{4})",jb)}
# 전체 순위표(위키 시즌 페이지 Drivers' championship, tools/hist_src/stand.json: [순위,이름,국기,출전]) 13위 아래 + 위 txt 상위 12명
ST=json.load(open('/home/user/karttowc.github.io/tools/hist_src/stand.json'))
def ent(en,nat,pos):
    en=ALIAS.get(en,en)
    if en in FK:k=FK[en];nm,_,by=K[k];return [nm,nat,by,pos,k]
    if en in JR:nm,by=JR[en];return [nm,nat,by,pos]
    if en in KO:return [KO[en],nat,JRBY.get(KO[en]),pos]
    miss.add(en)
out={};miss=set();starts={}
for y,d in ST.items():
    for ser,r in d.items():
        for p_,n,c,st in r:starts[(y,ser,norm(ALIAS.get(norm(n),norm(n))))]=st
miss=set()
for ser,files in (('F2',['/home/user/karttowc.github.io/tools/hist_src/jr_f2a.txt','/home/user/karttowc.github.io/tools/hist_src/jr_f2b.txt']),('F3',['/home/user/karttowc.github.io/tools/hist_src/jr_f3a.txt','/home/user/karttowc.github.io/tools/hist_src/jr_f3b.txt'])):
    for f in files:
        for line in open(f):
            y,rest=line.split(':',1)
            for part in rest.split(';'):
                m=re.match(r'\s*(\d+) (.+) ([A-Z]{3})\s*$',part);pos,en,nat=int(m.group(1)),norm(m.group(2)),m.group(3)
                if en in FK:k=FK[en];nm,_,by=K[k];e=[nm,nat,by,pos,k]
                elif en in JR:nm,by=JR[en];e=[nm,nat,by,pos]
                elif en in KO:e=[KO[en],nat,None,pos]
                else:miss.add(en);continue
                out.setdefault(y.strip(),{}).setdefault(ser,[]).append(e);e.append(norm(en))
for y,d in ST.items():
    for ser,r in d.items():
        for p_,n,c,st in r:
            if not p_.isdigit() or int(p_)<=12 or 0<st<=3:continue  # 한 라운드 대타(3경기 이하) 뺌, 출전 0은 표 모양이 달라 못 셈(2020 F3)
            e=ent(norm(n),NAT.get(c,c),int(p_))
            if e:e.append(norm(ALIAS.get(norm(n),norm(n))));out.setdefault(y,{}).setdefault(ser,[]).append(e)
# 같은 해 F2·F3 둘 다면 더 많이 뛴 쪽만(같으면 순위 높은 쪽)
for y,d in out.items():
    a2={e[-1]:e for e in d.get('F2',[])};a3={e[-1]:e for e in d.get('F3',[])}
    for k in set(a2)&set(a3):
        s2,s3=[starts.get((y,s,k),0) or 18 for s in ('F2','F3')]  # 출전 0 = 못 셈(2020 F3), 풀시즌으로
        drop='F3' if (s2,-a2[k][3])>(s3,-a3[k][3]) else 'F2';d[drop]=[e for e in d[drop] if e[-1]!=k];print('both',y,k,'drop',drop,s2,s3)
    for ser in d:
        d[ser].sort(key=lambda e:e[3])
        for e in d[ser]:e.pop()
print('missing',miss)
H=json.load(open('/home/user/karttowc.github.io/data/history.json'))
H['jr']=out;json.dump(H,open('/home/user/karttowc.github.io/data/history.json','w'),ensure_ascii=False,separators=(',',':'))
print({y:{s:len(v) for s,v in d.items()} for y,d in sorted(out.items())})
