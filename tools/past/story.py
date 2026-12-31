# the six memories: what is said, in the voice each of them had when he was alive, and what one sees meanwhile. the pictures come from Google Flow (prompts in flow.py)
S={
'crawler':[
 ('이 건물, 내가 지은 거예요. 한 층, 한 층.','공사장. 도시락 뚜껑 안쪽에 아이가 그린 그림. 웃는 남자'),
 ('다 지으면 우리 막내 손 잡고, 맨 먼저 들어오기로 했는데.','해 질 녘, 울타리 밖에서 아이를 목말 태우고 건물을 올려다보는 뒷모습'),
 ('그날은… 지하부터 무너졌어요.','지하. 매달린 전구가 흔들리고 먼지가 쏟아지고 꺼짐'),
 ('망치로 두드렸어요. 하루… 이틀… 사흘.','캄캄한 데서 배관을 두드리는 손. 틈으로 가는 빛 한 줄기'),
 ('위에서 누가 그러더라고요. 다 나왔습니다, 라고.','틈 너머로 구조대 불빛이 하나씩 멀어짐'),
 ('…한 명, 덜 나왔는데.','다 지어진 건물 앞에 그림을 들고 혼자 서 있는 아이')],
'woman':[
 ('그 사람은 우산을 늘 제 쪽으로 기울였어요. 그래서 맨날, 한쪽 어깨만 젖었죠.','비 오는 거리, 한 우산 속 두 사람의 뒷모습. 남자 어깨가 젖음'),
 ('그날도 전화로 그랬어요. 금방 갈 테니까, 기다리라고.','경기장 앞 공중전화 옆에서 웃는 여자'),
 ('가게 불이 하나씩 꺼졌어요. 비가 그쳤다가, 또 왔고요.','가게 불이 하나씩 꺼지고 여자만 서 있음'),
 ('언제부턴가… 아무도 저를 안 보더라고요.','우산 쓴 사람들이 스쳐 지나감. 여자가 옅어짐'),
 ('기다리는 건 괜찮았어요. 버려진 줄 알고… 그게 추웠어요.','젖은 손, 빗물이 번진 편지'),
 ('그 사람… 지금도 오는 중일까요.','텅 빈 거리에 빗소리만')],
'cover':[
 ('집도 걸고, 결혼반지도 걸었어. 그날, 권투 경기에.','전당포 창구에 반지를 내려놓는 손'),
 ('빚쟁이들 피해서, 주차장 차 덮개 밑에 숨었지. 라디오 하나 끼고.','주차장, 덮개 밑에 누워 라디오를 귀에 댄 남자'),
 ('노란 비옷 입은 애가 지나가더라. 콧노래를 부르면서.','덮개 틈으로 보이는 노란 장화와 비옷 자락'),
 ('차가 달려오는 게 보였어. 비키라고, 소리 한 번만 질렀으면 되는데.','멀리서 다가오는 불빛 두 개에 비친 남자의 눈'),
 ('들킬까 봐… 내 입을 막았어. 이 손으로.','두 손으로 자기 입을 막은 남자'),
 ('그 뒤로 덮개를 못 걷겠더라. 밖에, 애가 서 있을까 봐.','덮개가 다시 내려오고 라디오 불빛만')],
'boxer':[
 ('글러브 하나로 버텼어. 링이 제일 밝아서, 거기가 좋았거든.','허름한 체육관에서 혼자 샌드백을 치는 큰 남자. 창으로 드는 빛'),
 ('제일 큰 경기였는데… 상대가 링 밖으로 뛰쳐나갔어.','환한 링, 로프를 넘어 달려 나가는 상대의 뒷모습'),
 ('심판이 빈 바닥에 열을 셌지. 그게 내가 이긴 경기야.','빈 바닥을 짚고 세는 심판, 멍하니 선 남자'),
 ('다음 날 신문에 났어. 돈으로 산 승리라고.','비 맞은 신문, 등 돌리는 사람들'),
 ('아니라고, 아니라고 했는데… 아무도 안 들어 줬어.','체육관 간판 불이 꺼지고 글러브를 못에 거는 손'),
 ('난 그냥, 끝까지 해 보고 싶었어. 한 번만 다시 붙자. 열 셀 때까지, 기다릴게.','불 꺼진 링에 혼자 서 있는 남자')],
'guard':[
 ('딸이 태어난 날, 글러브도 못 벗고 뛰어갔어. 이 손으로 처음 안았지.','글러브 낀 팔로 갓난아기를 안은 남자, 병원 창가'),
 ('노란 비옷을 사 줬더니, 해 나는 날에도 입고 다녔어.','맑은 날 노란 비옷 입고 물웅덩이를 밟는 아이와 웃는 아빠'),
 ('오늘만 이기면 바다 보러 가자고. 손가락까지 걸었는데.','대기실에서 글러브 낀 손과 새끼손가락을 거는 아이'),
 ('시합 종이 울리는데, 전화가 왔어. 주차장에서… 사고가 났다고.','링 종과 울리는 전화, 돌아보는 남자'),
 ('장화가… 한 짝밖에 없더라.','젖은 주차장 바닥에 노란 장화 한 짝. 멀어지는 빨간 불빛'),
 ('그래서 밤마다 찾아. 숨바꼭질을 좋아했거든. 못 찾겠다… 꾀꼬리.','손전등을 들고 어두운 주차장을 걷는 경비원의 뒷모습')],
'long':[
 ('키 커서 좋은 건 딱 하나였어. 우산을 높이 들 수 있는 거.','우산을 높이 들고 여자 쪽으로 기울이는 키 큰 남자'),
 ('그날도 금방 간다고 했어. 진짜 금방 가려고 했는데.','주차장 초소에서 우산을 챙겨 나서는 남자'),
 ('주차장에서, 애가 혼자 울고 있더라. 아빠를 잃어버렸대.','기둥 옆에 쪼그려 앉은 노란 비옷 아이, 무릎을 굽힌 남자'),
 ('아빠 올 때까지만 놀아 주기로 했지. 무궁화 꽃이… 피었습니다.','벽에 팔을 대고 눈을 가린 남자, 뒤에서 살금살금 오는 아이'),
 ('그때 등 뒤에서, 차 소리가 났어.','벽에 커지는 그림자와 하얗게 번지는 빛'),
 ('웃음소리가… 뚝, 끊겼어.','젖은 주차장 바닥에 우산과 장화 한 짝, 비상등만 깜빡이는 차'),
 ('아무도 그만하자고 안 해서… 아직도 하고 있어.','어두운 주차장, 벽에 기대 선 아주 긴 그림자와 바닥에 놓인 우산')],
# this one is not told in pictures: the game shows it itself (m/then.js, me.py)
'me':[
 ('여보세요. 신고할 게 있어요.','지금, 차 안. 전화기에 112'),
 ('그날 밤에, 비가 왔어요. 주차장으로 내려가는데… 전화가 울렸어요.','운전석. 앞유리의 빗방울과 와이퍼, 울리는 전화기'),
 ('딱 한 번… 딱 한 번 내려다봤어요.','눈이 전화기로 내려가고, 앞유리 구석에 노란 비옷. 모든 것이 멈춤'),
 ('앞에 애가 있었어요. 키 큰 남자랑, 무궁화 꽃 놀이를 하고 있었어요. 웃으면서.','멈춘 채로 차 밖으로. 아이와, 벽에 팔을 대고 세는 남자'),
 ('차 덮개 밑에 숨은 사람도 있었어요. 그 사람은, 다 봤어요.','차 옆에 덮개를 쓴 사람, 라디오 불빛'),
 ('저만… 앞을 안 보고 있었어요.','다시 운전석. 전화기만 밝음'),
 ('웃음소리가… 뚝, 끊겼어요.','캄캄함'),
 ('내려서 봤어야 했는데… 문을 못 열었어요.','금 간 앞유리, 비상등, 우산과 장화 한 짝. 눈이 문으로 갔다가 내려감'),
 ('그리고 그냥… 갔어요.','장화 뒤로 불빛 두 개가 뒷걸음쳐 멀어짐'),
 ('애 아빠가 뛰어왔대요. 시합하다 말고, 글러브도 못 벗고.','장화를 든 채 무릎 꿇은 아빠'),
 ('다들 그날 밤에 멈춰 있는데… 저만, 잊고 살았어요.','모두가 지금 모습으로 바뀌고, 불이 꺼짐'),
 ('그날 밤 그 차… 제가 운전했어요.','지금, 차 안. 밖이 밝아 옴')]}
V={ # the voices, said in words. the wet woman has hers already, the tall man is asked for here too
'crawler':'A Korean construction worker in his fifties. Warm, low, a little hoarse, humble and honest. He speaks slowly and quietly, with a tired smile in his voice that breaks at the end, as if he were telling it to somebody for the first time. Restrained and very sad. Natural acting like in a serious Korean film, realistic human voice, close microphone, no music, no background noise.',
'cover':'A Korean man in his fifties with a husky, worn smoker\'s voice. Bitter, ashamed, almost mumbling, he confesses something he has never told anybody. Slow, with heavy breaths and small pauses, close to tears but hiding it. Natural acting like in a serious Korean film, realistic human voice, close microphone, no music, no background noise.',
'boxer':'A big, gentle Korean man in his thirties with a deep, soft chest voice. Simple, honest, slow, hurt; he holds back his tears and tries to sound calm. Natural acting like in a serious Korean film, realistic human voice, close microphone, no music, no background noise.',
'guard':'A Korean father of about forty. Low, gentle, exhausted voice full of love; it trembles and nearly breaks, he swallows and goes on very quietly. Natural acting like in a serious Korean film, realistic human voice, close microphone, no music, no background noise.',
'long':'A tall, shy Korean man in his late twenties. Soft, light, kind voice, a little clumsy, speaking slowly and quietly with a faint smile, sad underneath. Natural acting like in a serious Korean film, realistic human voice, close microphone, no music, no background noise.'}
