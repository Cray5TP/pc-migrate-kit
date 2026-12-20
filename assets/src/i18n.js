// Korean strings for every image. Pages add ?lang=ko to switch; elements carry data-k="key".
const KO = {
  hero_h1: '새 PC로 옮겨도<br>쓰던 환경이 <em>하나도</em><br>빠지지 않게.',
  hero_sub: 'Windows PC를 목록(매니페스트)으로 적어 두고, 새 PC에서 항목마다 통과·실패와 해결 명령을 보여 줘요. 비밀번호·키는 절대 옮기지 않아요.',
  hero_eyebrow: '새 PC 점검표 · 실측',
  hero_c1: '시뮬레이션 PC 200대 · 119개 항목',
  hero_big_l: '심어 둔 문제를 모두 잡았어요 · 오탐 0건',
  hero_r1: '이 PC 목록 만들기 (항목 {{real_pc.items}}개)',
  hero_r2: '새 PC 점검 (같은 PC에서)',
  hero_note: '가짜 비밀 8개를 곳곳에 심었지만 목록에 새어 나온 건 <b>0개</b>예요.',
  hero_chip1: '앱', hero_chip2: '가상환경', hero_chip3: '예약 작업', hero_chip4: '폴더 연결',
  res_title: '무엇을 잡았고, 얼마나 빠르고, 무엇을 건드리지 않는지',
  res_eyebrow: 'pc-migrate-kit · 이 PC에서 실측',
  res_c1: '① 빠뜨린 항목 잡기 (시뮬레이션 새 PC 200대)',
  res_c1_note: '정상 항목 {{catch.clean_items_checked|n}}개를 함께 점검 → 오탐 <b>{{catch.false_alarms}}</b>건',
  res_c2: '② 속도 (이 PC, 읽기만 함)',
  res_s1: '목록 만들기 (중앙값, 3회)', res_s2: '새 PC 점검 (실제 스캔)', res_s3: '폴더 300개+가상환경 12개 훑기', res_s4: '항목 953개 비교',
  res_c2_note: '시간의 대부분은 Windows 예약 작업 조회({{real_pc.seconds_by_step.tasks|r}}초)예요.',
  res_c3: '③ 비밀 유출 검사', res_c3_big: '새어 나온 가짜 비밀',
  res_p1: '환경 변수 값', res_p2: '.env 파일', res_p3: 'SSH 키', res_p4: 'credentials.json', res_p5: '브라우저 쿠키', res_p6: '브라우저 로그인 데이터', res_p7: 'pyvenv.cfg 명령줄', res_p8: '예약 작업 인자',
  res_sec: {winget:'winget 앱', python:'Python', node:'Node.js', venvs:'가상환경', path:'PATH', tasks:'예약 작업', junctions:'폴더 연결', env:'환경 변수 이름'},
  res_leak:'유출 0', res_items:'개 항목',
  ba_before: '전', ba_after: '후',
  ba_cap_before: '기억에 의존해 쓰는 점검표. 대개 이렇게 비어 있어요 (예시)',
  ba_cap_after: '`pcmigrate check`의 실제 출력 (가짜 데이터로 만든 새 PC)',
  ba_t: '새 PC 할 일 (기억으로 적음)',
  ba_l1: '앱 설치 ... 뭐였더라?', ba_l2: 'Python ... 몇 버전?', ba_l3: 'Node', ba_l4: '가상환경 ... 어디에 있었지?', ba_l5: 'PATH ... ???', ba_l6: '매일 도는 그 작업', ba_l7: '폴더 연결(링크)', ba_l8: '??? 뭔가 더 있었는데',
  flow_old: '옛 PC', flow_new: '새 PC', flow_inv: '목록 만들기', flow_chk: '점검', flow_man: '목록 파일 (비밀 없음)',
  flow_t1: '1. 읽기만 하는 스캔', flow_t2: '2. manifest.json', flow_t3: '3. 항목별 통과/실패',
  flow_sec: {winget:'앱', python:'Python', venvs:'가상환경', path:'PATH', tasks:'예약 작업', junctions:'폴더 연결'},
  flow_fix: '해결 명령도 같이 보여 줘요'
};
const IS_KO = location.search.includes('lang=ko');
const T = (k, en) => (IS_KO && KO[k] !== undefined ? KO[k] : en);
if (IS_KO) {
  document.documentElement.classList.add('ko');
  addEventListener('DOMContentLoaded', () => document.querySelectorAll('[data-k]').forEach(e => {
    if (KO[e.dataset.k] !== undefined) e.innerHTML = KO[e.dataset.k];
  }));
}
