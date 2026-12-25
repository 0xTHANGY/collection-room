'use strict';
const $ = (id) => document.getElementById(id);
const I18N = {
  wardrobe: { ja: 'ワードローブ', en: 'Wardrobe', ko: '옷장', 'zh-Hans': '衣柜', 'zh-Hant': '衣櫃' },
  atlasNav: { ja: '図鑑', en: 'Atlas', ko: '도감', 'zh-Hans': '图鉴', 'zh-Hant': '圖鑑' },
  atlasAll: { ja: 'すべて', en: 'All', ko: '전체', 'zh-Hans': '全部', 'zh-Hant': '全部' },
  outfitNav: { ja: 'コーディネート提案', en: 'Outfit recommendations', ko: '옷차림 추천', 'zh-Hans': '穿搭推荐', 'zh-Hant': '穿搭推薦' },
  outfitTitle: { ja: 'コーディネート提案', en: 'Outfit recommendations', ko: '옷차림 추천', 'zh-Hans': '推荐穿搭', 'zh-Hant': '穿搭推薦' },
  outfitNote: { ja: '選択肢とコーディネートはサンプルです。', en: 'The options and outfits are samples.', ko: '선택 항목과 옷차림은 예시입니다.', 'zh-Hans': '以下选项与搭配仅作示例。', 'zh-Hant': '以下選項與搭配僅作示例。' },
  outfitWeather: { ja: '天気', en: 'Weather', ko: '날씨', 'zh-Hans': '天气', 'zh-Hant': '天氣' },
  outfitOccasion: { ja: 'シーン', en: 'Occasion', ko: '상황', 'zh-Hans': '场合', 'zh-Hant': '場合' },
  outfitSunny: { ja: '晴れ', en: 'Sunny', ko: '맑음', 'zh-Hans': '晴', 'zh-Hant': '晴' },
  outfitRainy: { ja: '雨', en: 'Rainy', ko: '비', 'zh-Hans': '雨', 'zh-Hant': '雨' },
  outfitCold: { ja: '寒い', en: 'Cold', ko: '추움', 'zh-Hans': '冷', 'zh-Hant': '冷' },
  outfitHot: { ja: '暑い', en: 'Hot', ko: '더움', 'zh-Hans': '热', 'zh-Hant': '熱' },
  outfitCasual: { ja: '普段着', en: 'Casual', ko: '캐주얼', 'zh-Hans': '休闲', 'zh-Hant': '休閒' },
  outfitFormal: { ja: 'フォーマル', en: 'Formal', ko: '격식 있는 자리', 'zh-Hans': '正装', 'zh-Hant': '正裝' },
  outfitSport: { ja: 'スポーツ', en: 'Sport', ko: '운동', 'zh-Hans': '运动', 'zh-Hant': '運動' },
  outfitStepWeather: { ja: '天気で絞り込む', en: 'Filter by weather', ko: '날씨로 거르기', 'zh-Hans': '按天气筛选', 'zh-Hant': '按天氣篩選' },
  outfitStepOccasion: { ja: 'シーンで雰囲気を決める', en: 'Set the tone by occasion', ko: '상황에 맞춰 분위기 정하기', 'zh-Hans': '按场合定调', 'zh-Hant': '按場合定調' },
  outfitStepScore: { ja: '色とフィット感で評価する', en: 'Score by color and fit', ko: '색상과 핏으로 점수 매기기', 'zh-Hans': '按颜色与版型评分', 'zh-Hant': '按顏色與版型評分' },
  outfitSample: { ja: 'コーディネート例', en: 'Sample outfit', ko: '옷차림 예시', 'zh-Hans': '示例穿搭', 'zh-Hant': '示例穿搭' },
  outfitLoading: { ja: 'コーディネートを検索中…', en: 'Finding an outfit…', ko: '어울리는 옷차림을 찾는 중…', 'zh-Hans': '正在寻找搭配…', 'zh-Hant': '正在尋找搭配…' },
  outfitEmpty: { ja: 'この天気とシーンに合うコーディネートが見つかりませんでした。別の組み合わせをお試しください。', en: 'There’s no outfit for this weather and occasion yet. Try another combination.', ko: '이 날씨와 상황에 맞는 옷차림이 아직 없어요. 다른 조합을 선택해 보세요.', 'zh-Hans': '这个天气和场合暂时没有合适的搭配，试试其他组合。', 'zh-Hant': '這個天氣和場合暫時沒有合適的搭配，試試其他組合。' },
  outfitError: { ja: 'コーディネートを読み込めませんでした。ページを再読み込みしてください。', en: 'Outfits couldn’t load. Refresh the page to try again.', ko: '옷차림을 불러오지 못했어요. 페이지를 새로고침해 주세요.', 'zh-Hans': '搭配加载失败，请刷新页面重试。', 'zh-Hant': '搭配載入失敗，請重新整理頁面再試。' },
  outfitSwap: { ja: '別のコーデに替える', en: 'Show other outfits', ko: '다른 코디 보기', 'zh-Hans': '换一套', 'zh-Hant': '換一套' },
  outfitClose: { ja: 'コーディネート画像を閉じる', en: 'Close outfit image', ko: '착장 이미지 닫기', 'zh-Hans': '关闭搭配图片', 'zh-Hant': '關閉搭配圖片' },
  enterMainRoom: { ja: 'メインルームへ →', en: 'Visit the Main Room →', ko: '메인 룸 들어가기 →', 'zh-Hans': '走进主房间 →', 'zh-Hant': '走進主房間 →' },
  pendant: { ja: 'ホームのダークモード（ペンダントライト）', en: 'Homepage dark mode (pendant light)', ko: '홈 화면 다크 모드(펜던트 조명)', 'zh-Hans': '首页深色模式（吊灯）', 'zh-Hant': '首頁深色模式（吊燈）' },
  pendantDetail: { ja: 'ペンダントライトの詳細を開く', en: 'Open pendant light details', ko: '펜던트 조명 상세 정보 열기', 'zh-Hans': '打开吊灯详情', 'zh-Hant': '開啟吊燈詳情' },
  newYorkTime: { ja: 'ニューヨーク時刻', en: 'New York time', ko: '뉴욕 시간', 'zh-Hans': '纽约时间', 'zh-Hant': '紐約時間' },
  newYorkDate: { ja: 'ニューヨークの日付', en: 'New York date', ko: '뉴욕 날짜', 'zh-Hans': '纽约日期', 'zh-Hant': '紐約日期' },
  switchRoom: { ja: '部屋を切り替える', en: 'Switch room', ko: '방 전환', 'zh-Hans': '切换房间', 'zh-Hant': '切換房間' },
  prevRoom: { ja: '前の部屋', en: 'Previous room', ko: '이전 방', 'zh-Hans': '上一间', 'zh-Hant': '上一間' },
  nextRoom: { ja: '次の部屋', en: 'Next room', ko: '다음 방', 'zh-Hans': '下一间', 'zh-Hant': '下一間' },
  wordmark: { ja: 'COLLECTION ROOM', en: 'COLLECTION ROOM', ko: 'COLLECTION ROOM', 'zh-Hans': 'COLLECTION ROOM', 'zh-Hant': 'COLLECTION ROOM' },
  mark: { ja: '⌑', en: '⌑', ko: '⌑', 'zh-Hans': '⌑', 'zh-Hant': '⌑' },
  edition: { ja: '/ 001', en: '/ 001', ko: '/ 001', 'zh-Hans': '/ 001', 'zh-Hant': '/ 001' },
  headerNote: { ja: 'A personal collection', en: 'A personal collection', ko: 'A personal collection', 'zh-Hans': 'A personal collection', 'zh-Hant': 'A personal collection' },
  introEyebrow: { ja: 'OBJECTS, KEPT CLOSE', en: 'OBJECTS, KEPT CLOSE', ko: 'OBJECTS, KEPT CLOSE', 'zh-Hans': 'OBJECTS, KEPT CLOSE', 'zh-Hant': 'OBJECTS, KEPT CLOSE' },
  roomsEyebrow: { ja: 'COLLECTION / ROOMS', en: 'COLLECTION / ROOMS', ko: 'COLLECTION / ROOMS', 'zh-Hans': 'COLLECTION / ROOMS', 'zh-Hant': 'COLLECTION / ROOMS' },
  version: { ja: 'COLLECTION ROOM · V3.1.0', en: 'COLLECTION ROOM · V3.1.0', ko: 'COLLECTION ROOM · V3.1.0', 'zh-Hans': 'COLLECTION ROOM · V3.1.0', 'zh-Hant': 'COLLECTION ROOM · V3.1.0' },
  noscript: { ja: 'コレクションや一覧を見るには、JavaScriptを有効にしてください。', en: 'Enable JavaScript to browse the interactive collection and lists.', ko: '컬렉션과 목록을 둘러보려면 JavaScript를 활성화해 주세요.', 'zh-Hans': '请启用 JavaScript 以浏览互动收藏及清单。', 'zh-Hant': '請啟用 JavaScript 以瀏覽互動收藏及清單。' },
  storyHeading: { ja: 'STORY', en: 'STORY', ko: 'STORY', 'zh-Hans': 'STORY', 'zh-Hant': 'STORY' },
  storyTranslation: { ja: '', en: '', ko: '', 'zh-Hans': ' / 故事', 'zh-Hant': ' / 故事' },
  relatedHeading: { ja: '関連アイテム', en: 'RELATED', ko: '관련 소장품', 'zh-Hans': '相关藏品', 'zh-Hant': '相關藏品' },
  storyPending: { ja: 'エピソードは準備中です。', en: 'Story pending.', ko: '이야기는 준비 중입니다.', 'zh-Hans': '故事待补充', 'zh-Hant': '故事待補充' },
  prevChevron: { ja: '‹', en: '‹', ko: '‹', 'zh-Hans': '‹', 'zh-Hant': '‹' },
  nextChevron: { ja: '›', en: '›', ko: '›', 'zh-Hans': '›', 'zh-Hant': '›' },
  upArrow: { ja: '↑', en: '↑', ko: '↑', 'zh-Hans': '↑', 'zh-Hant': '↑' },
  backArrow: { ja: '←', en: '←', ko: '←', 'zh-Hans': '←', 'zh-Hant': '←' },
  closeMark: { ja: '✕', en: '✕', ko: '✕', 'zh-Hans': '✕', 'zh-Hant': '✕' },
  prevZoneLabel: { ja: '前のエリア', en: 'Previous zone', ko: '이전 구역', 'zh-Hans': '上一区', 'zh-Hant': '上一區' },
  nextZoneLabel: { ja: '次のエリア', en: 'Next zone', ko: '다음 구역', 'zh-Hans': '下一区', 'zh-Hant': '下一區' },
  itemCode: { ja: '商品番号', en: 'Item code', ko: '상품 코드', 'zh-Hans': '商品编号', 'zh-Hant': '商品編號' },
  likelyMatch: { ja: '推定', en: 'Likely match', ko: '추정', 'zh-Hans': '可能款式', 'zh-Hant': '可能款式' },
  objectCount: { ja: n => `${n}点`, en: n => `${n} ${n === 1 ? 'object' : 'objects'}`, ko: n => `${n}개`, 'zh-Hans': n => `${n} 件`, 'zh-Hant': n => `${n} 件` },
  roomCount: { ja: n => `${n}室`, en: n => `${n} ${n === 1 ? 'room' : 'rooms'}`, ko: n => `${n}개 방`, 'zh-Hans': n => `${n} 间`, 'zh-Hant': n => `${n} 間` },
  searchResultCount: { ja: (q, count) => `「${q}」 · ${count}`, en: (q, count) => `“${q}” · ${count}`, ko: (q, count) => `“${q}” · ${count}`, 'zh-Hans': (q, count) => `“${q}” · ${count}`, 'zh-Hant': (q, count) => `「${q}」 · ${count}` },
  unavailableForItem: { ja: (message, name) => `${message} · ${name}`, en: message => message, ko: (message, name) => `${message} · ${name}`, 'zh-Hans': (message, name) => `${message} · ${name}`, 'zh-Hant': (message, name) => `${message} · ${name}` },
  title: { ja: 'コレクションルーム · Collection Room', en: 'Collection Room', ko: '컬렉션 룸 · Collection Room', 'zh-Hans': '收藏房间 · Collection Room', 'zh-Hant': '收藏房間 · Collection Room' },
  home: { ja: 'コレクションルーム', en: 'Collection Room', ko: '컬렉션 룸', 'zh-Hans': '收藏房间', 'zh-Hant': '收藏房間' },
  homeLink: { ja: 'コレクションルームのホーム', en: 'Collection Room home', ko: '컬렉션 룸 홈', 'zh-Hans': '收藏房间首页', 'zh-Hant': '收藏房間首頁' },
  language: { ja: '言語', en: 'Language', ko: '언어', 'zh-Hans': '语言', 'zh-Hant': '語言' },
  invite: { ja: 'どのコレクションにも、居場所がある。', en: 'Every object in the collection has a place.', ko: '소장품마다 저마다의 자리가 있어요.', 'zh-Hans': '每件收藏，都有一个位置。', 'zh-Hant': '每件收藏，都有一個位置。' },
  explore: { ja: '部屋の品をタップして、ゆっくり見ていってください。', en: 'Tap the objects in the room and take your time looking around.', ko: '방 안의 물건을 눌러 천천히 둘러보세요.', 'zh-Hans': '点点房间里的物件，慢慢看。', 'zh-Hant': '點點房間裡的物件，慢慢看。' },
  featured: { ja: 'ピックアップ', en: 'Featured', ko: '추천 소장품', 'zh-Hans': '精选', 'zh-Hant': '精選' },
  overview: { ja: '部屋の一覧', en: 'Room overview', ko: '방 한눈에 보기', 'zh-Hans': '分室总览', 'zh-Hant': '分室總覽' },
  search: { ja: '検索', en: 'Search', ko: '검색', 'zh-Hans': '搜索', 'zh-Hant': '搜尋' },
  searchLabel: { ja: 'コレクションを検索', en: 'Search the collection', ko: '소장품 검색', 'zh-Hans': '搜索藏品', 'zh-Hant': '搜尋藏品' },
  placeholder: { ja: '名前・ブランド・カテゴリで検索', en: 'Search by name, brand or category', ko: '이름, 브랜드 또는 분류로 검색', 'zh-Hans': '搜索名称、品牌或分类', 'zh-Hant': '搜尋名稱、品牌或分類' },
  all: { ja: 'すべて見る →', en: 'View all →', ko: '모두 보기 →', 'zh-Hans': '查看全部 →', 'zh-Hant': '查看全部 →' },
  prev: { ja: '前へ', en: 'Previous', ko: '이전', 'zh-Hans': '上一组', 'zh-Hant': '上一組' },
  next: { ja: '次へ', en: 'Next', ko: '다음', 'zh-Hans': '下一组', 'zh-Hant': '下一組' },
  rooms: { ja: 'コレクションの部屋', en: 'Collection rooms', ko: '컬렉션 전시실', 'zh-Hans': '收藏分室', 'zh-Hant': '收藏分室' },
  back: { ja: '← コレクションルーム', en: '← Collection Room', ko: '← 컬렉션 룸', 'zh-Hans': '← 收藏房间', 'zh-Hant': '← 收藏房間' },
  top: { ja: 'ページの先頭へ', en: 'Back to top', ko: '맨 위로', 'zh-Hans': '回到顶部', 'zh-Hant': '回到頂端' },
  motto: { ja: 'コレクションは、日々の暮らしの足跡。', en: 'A collection is the trace left by everyday life.', ko: '컬렉션은 일상이 남긴 흔적입니다.', 'zh-Hans': '收藏，是日常留下的痕迹。', 'zh-Hant': '收藏，是日常留下的痕跡。' },
  close: { ja: 'アイテムの詳細を閉じる', en: 'Close item details', ko: '소장품 상세 정보 닫기', 'zh-Hans': '关闭收藏卡片', 'zh-Hant': '關閉收藏卡片' },
  loading: { ja: '写真を読み込み中…', en: 'Loading photo…', ko: '사진을 불러오는 중…', 'zh-Hans': '照片加载中…', 'zh-Hant': '照片載入中…' },
  enter: { ja: '部屋に入る →', en: 'Enter room →', ko: '방 들어가기 →', 'zh-Hans': '进入房间 →', 'zh-Hant': '進入房間 →' },
  empty: { ja: '該当するアイテムが見つかりません', en: 'No matching objects found', ko: '검색 결과가 없습니다', 'zh-Hans': '没有找到相关藏品', 'zh-Hant': '找不到相關藏品' },
  clothing: { ja: '衣類', en: 'Clothing', ko: '의류', 'zh-Hans': '服装', 'zh-Hant': '服裝' },
  bags: { ja: 'バッグ・アクセサリー', en: 'Bags & Accessories', ko: '가방 및 액세서리', 'zh-Hans': '包袋配饰', 'zh-Hant': '包袋配飾' },
  objects: { ja: 'インテリア・雑貨', en: 'Home & Objects', ko: '생활 소품', 'zh-Hans': '家居物件', 'zh-Hant': '居家物件' },
  error: { ja: '部屋の一覧を読み込めませんでした。ページを再読み込みしてください。', en: 'The room list failed to load. Please refresh and try again.', ko: '방 목록을 불러오지 못했습니다. 새로고침 후 다시 시도해 주세요.', 'zh-Hans': '分室清单加载失败，请刷新重试。', 'zh-Hant': '無法載入分室清單，請重新整理後再試。' },
  brand: { ja: 'ブランド不明', en: 'Brand unknown', ko: '브랜드 미상', 'zh-Hans': '品牌待补充', 'zh-Hant': '品牌待補充' },
  official: { ja: '正式名称', en: 'Official name', ko: '공식 명칭', 'zh-Hans': '正式名称', 'zh-Hant': '正式名稱' },
  series: { ja: 'シリーズ', en: 'Series', ko: '시리즈', 'zh-Hans': '系列', 'zh-Hant': '系列' },
  year: { ja: '年', en: 'Year', ko: '연도', 'zh-Hans': '年份', 'zh-Hant': '年份' },
  size: { ja: 'サイズ', en: 'Size', ko: '크기', 'zh-Hans': '尺寸', 'zh-Hant': '尺寸' },
  disc: { ja: 'レコード盤の写真', en: 'Record disc photo', ko: '음반 사진', 'zh-Hans': '唱片盘面照片', 'zh-Hant': '唱片盤面照片' },
  backPhoto: { ja: 'ジャケット裏面の写真', en: 'Back cover photo', ko: '재킷 뒷면 사진', 'zh-Hans': '封套背面照片', 'zh-Hant': '封套背面照片' },
  unavailable: { ja: '現在、写真を表示できません', en: 'Photo unavailable.', ko: '지금은 사진을 표시할 수 없습니다', 'zh-Hans': '照片暂时无法显示', 'zh-Hant': '暫時無法顯示照片' },
  coming: { ja: '写真は準備中です', en: 'Photo coming', ko: '사진은 준비 중입니다', 'zh-Hans': '照片待补充 · Photo coming', 'zh-Hant': '照片待補充 · Photo coming' },
  shelf: { ja: 'レコード棚', en: 'Record shelf', ko: '음반 선반', 'zh-Hans': '唱片架', 'zh-Hant': '唱片架' },
  playing: { ja: '再生中', en: 'Now playing', ko: '지금 재생 중', 'zh-Hans': '正在播放', 'zh-Hant': '正在播放' },
  details: { ja: '詳細を見る', en: 'Details', ko: '상세 보기', 'zh-Hans': '查看详情', 'zh-Hant': '查看詳情' },
  recordTitle: { ja: 'タイトル', en: 'Title', ko: '제목', 'zh-Hans': '标题', 'zh-Hant': '標題' },
  artist: { ja: 'アーティスト', en: 'Artist', ko: '아티스트', 'zh-Hans': '艺人', 'zh-Hant': '藝人' },
  label: { ja: 'レーベル', en: 'Label', ko: '레이블', 'zh-Hans': '厂牌', 'zh-Hant': '唱片公司' },
  format: { ja: 'フォーマット', en: 'Format', ko: '형식', 'zh-Hans': '格式', 'zh-Hant': '格式' },
  record: { ja: 'レコード', en: 'Record', ko: '음반', 'zh-Hans': '唱片', 'zh-Hant': '唱片' },
  pending: { ja: '未登録', en: ' pending', ko: ' 미등록', 'zh-Hans': '待补充', 'zh-Hant': '待補充' },
  photoPending: { ja: '写真準備中', en: 'Photo pending', ko: '사진 준비 중', 'zh-Hans': '照片待补充', 'zh-Hant': '照片待補充' },
  navigation: { ja: '部屋のナビゲーション', en: 'Room navigation', ko: '전시실 탐색', 'zh-Hans': '分室导航', 'zh-Hant': '分室導覽' },
  zones: { ja: 'エリア', en: 'Zones', ko: '구역', 'zh-Hans': '区域', 'zh-Hant': '區域' },
  prevZone: { ja: '← 前のエリア', en: '← Prev', ko: '← 이전 구역', 'zh-Hans': '← 上一区', 'zh-Hant': '← 上一區' },
  nextZone: { ja: '次のエリア →', en: 'Next →', ko: '다음 구역 →', 'zh-Hans': '下一区 →', 'zh-Hant': '下一區 →' },
  hint: { ja: '品物をクリックするか、一覧から選ぶと詳細が開きます。', en: 'Click an object or select it from the list to open its details.', ko: '물건을 클릭하거나 목록에서 선택하면 상세 정보를 볼 수 있어요.', 'zh-Hans': '点击物件，或从清单打开收藏卡片。', 'zh-Hant': '點選物件，或從清單開啟收藏卡片。' },
  listHint: { ja: '品物の配置は準備中です。一覧から選ぶと詳細が開きます。', en: 'Object positions are pending. Select an object from the list to open its details.', ko: '물건 배치는 준비 중입니다. 목록에서 선택하면 상세 정보를 볼 수 있어요.', 'zh-Hans': '物件位置待补充，请从清单打开收藏卡片。', 'zh-Hant': '物件位置待補充，請從清單開啟收藏卡片。' },
};
const root = document.documentElement;
let lang = root.dataset.lang || 'zh-Hans';
const languageSelects = document.querySelectorAll('select.lang-toggle');
const isChinese = () => lang === 'zh-Hans' || lang === 'zh-Hant';
const translate = (locale, key, ...args) => {
  const value = I18N[key][locale];
  return typeof value === 'function' ? value(...args) : value;
};
const t = (key, ...args) => translate(lang, key, ...args);
const catalogLabels = [];
function bindLabel(node, getText) {
  const update = () => { node.textContent = getText(); };
  catalogLabels.push(update);
  update();
}
const outfitDialog = $('outfit-dialog');
const outfitCard = $('outfit-card');
const outfitSwap = $('outfit-swap');
let outfitOpener;
$('close-outfit-dialog').addEventListener('click', () => outfitDialog.close());
outfitDialog.addEventListener('click', event => {
  if (isBackdropClick(event, outfitDialog)) outfitDialog.close();
});
outfitDialog.addEventListener('close', () => {
  if (!$('outfit-view').hidden) {
    const target = outfitOpener?.isConnected ? outfitOpener : outfitCard.querySelector('button');
    target?.focus({ preventScroll: true });
  }
});

const outfitWeather = $('outfit-weather');
const outfitOccasion = $('outfit-occasion');
const outfitWeatherTags = { sunny: '晴', rainy: '雨', cold: '冷', hot: '热' };
const outfitOccasionTags = { sport: '运动', casual: '休闲', formal: '正装' };
const outfitLayerOrder = ['外层', '中层', '内搭', '连身', '下装', '鞋', '包', '帽', '配饰'];
const outfitNeutrals = new Set(['黑', '白', '灰', '米', '棕', '藏青']);
const outfitFitRanks = new Map([['修身', 0], ['常规', 1], ['宽松', 2], ['廓形', 3]]);
let outfitDataPromise;
let outfitItems;
const outfitsPerPage = 3;
let outfitCombination;
let outfitResults;
let outfitPageStart = 0;
let outfitOrderedCount = 0;

async function loadOutfitItems() {
  const [tags, data] = await Promise.all([fetchSiteJSON('data/outfit-tags.json'), loadCatalog()]);
  return data.items.flatMap(item => {
    const tag = tags[item.id];
    const image = [item.image, ...(item.card_images ?? []).map(source => source.src)].find(isSafePath);
    if (!tag || !image) return [];
    return [{ item, tag, image, complete: Boolean(tag.weather?.length && tag.occasion?.length &&
      tag.color?.primary && tag.fit && tag.layer) }];
  });
}

function outfitPairScore(a, b) {
  const aColors = new Set([a.tag.color?.primary, a.tag.color?.secondary].filter(Boolean));
  const bColors = new Set([b.tag.color?.primary, b.tag.color?.secondary].filter(Boolean));
  let score = 0;
  if (aColors.size && bColors.size) {
    const shared = [...aColors].filter(color => bColors.has(color)).length;
    if (shared) score += 3 * shared;
    else if ([...aColors].some(aColor => [...bColors].some(bColor => outfitNeutrals.has(aColor) && outfitNeutrals.has(bColor)))) score += 2;
    else if ([...aColors].some(color => outfitNeutrals.has(color)) || [...bColors].some(color => outfitNeutrals.has(color))) score += 1;
    else score -= 2;
  }
  const aFit = outfitFitRanks.get(a.tag.fit);
  const bFit = outfitFitRanks.get(b.tag.fit);
  if (aFit !== undefined && bFit !== undefined) {
    score += 1 - Math.abs(aFit - bFit);
    if (b.tag.layer === '外层' && a.tag.layer !== '下装' && bFit < aFit) score -= 2;
  }
  return score;
}

function findOutfits(items, weather, occasion) {
  const byLayer = new Map();
  const matchedIds = new Set();
  for (const piece of items) {
    const { tag } = piece;
    if (!tag.weather?.includes(weather) || !tag.occasion?.includes(occasion)) continue;
    if (matchedIds.has(piece.item.id)) continue;
    matchedIds.add(piece.item.id);
    if (!byLayer.has(tag.layer)) byLayer.set(tag.layer, []);
    byLayer.get(tag.layer).push(piece);
  }
  const layer = name => byLayer.get(name) ?? [];
  const partialOutfit = () => {
    const otherLayers = [...byLayer.keys()].filter(name => !outfitLayerOrder.includes(name));
    return { outfits: [], fallback: [...outfitLayerOrder, ...otherLayers].flatMap(layer) };
  };
  const needsOuter = weather === '冷' || weather === '雨';
  const shoes = layer('鞋');
  const outer = layer('外层');
  if (!shoes.length || (needsOuter && !outer.length)) return partialOutfit();

  const coats = needsOuter ? outer : [null];
  const tops = weather === '冷' ? [...layer('中层'), ...layer('内搭')] : [...layer('内搭'), ...layer('中层')];
  const bottoms = layer('下装');
  const bases = tops.flatMap(top => bottoms.map(bottom => [top, bottom]));
  bases.push(...layer('连身').map(piece => [piece]));

  // Each ID belongs to one layer, so these layer combinations produce unique item sets.
  const candidates = [];
  for (const base of bases) {
    for (const coat of coats) {
      const layers = coat ? [...base, coat] : base;
      for (const shoe of shoes) {
        const pieces = [...layers, shoe];
        let complete = 0;
        let harmony = 0;
        for (let j = 0; j < pieces.length; j++) {
          if (pieces[j].complete) complete++;
          for (let i = 0; i < j; i++) harmony += outfitPairScore(pieces[i], pieces[j]);
        }
        const pairs = pieces.length * (pieces.length - 1) / 2;
        const completeness = complete / pieces.length;
        candidates.push({ pieces, score: 5 * completeness + harmony / pairs });
      }
    }
  }
  const extras = ['包', '帽', '配饰'].flatMap(layerName =>
    layer(layerName).filter(extra => extra.complete).slice(0, 4));
  for (const candidate of candidates) {
    let bestExtra;
    let bestScore = 0;
    for (const extra of extras) {
      const score = 5 + candidate.pieces.reduce((total, piece) => total + outfitPairScore(piece, extra), 0) / candidate.pieces.length;
      if (score > bestScore || (score === bestScore && score > 0 && extra.item.id < bestExtra.item.id)) {
        bestExtra = extra;
        bestScore = score;
      }
    }
    if (bestExtra) {
      candidate.pieces.push(bestExtra);
      candidate.extra = bestExtra;
      candidate.score += bestScore;
    }
  }
  candidates.sort((a, b) => b.score - a.score);
  return candidates.length ? { outfits: candidates, fallback: [] } : partialOutfit();
}

if (new URLSearchParams(location.search).has('outfit-test')) {
  window.__outfitTest = {
    load: loadOutfitItems,
    find: findOutfits,
    orderPage: orderOutfitPage,
    getPage: getOutfitPage,
    pageSize: outfitsPerPage,
    weather: outfitWeatherTags,
    occasion: outfitOccasionTags,
    async getResults(weather, occasion) {
      const items = await loadOutfitItems();
      return findOutfits(items, weather, occasion);
    }
  };
}

function orderOutfitPage(outfits, start) {
  const end = Math.min(start + outfitsPerPage, outfits.length);
  const used = new Set(outfits[start].pieces);
  for (let index = start + 1; index < end; index++) {
    let best = index;
    let fewestShared = Infinity;
    // Consider nearby ranked choices to vary pieces without rescanning the whole list.
    for (let candidate = index; candidate < Math.min(index + 96, outfits.length); candidate++) {
      let shared = 0;
      for (const piece of outfits[candidate].pieces) {
        if (used.has(piece)) shared++;
      }
      if (shared < fewestShared) {
        best = candidate;
        fewestShared = shared;
        if (!shared) break;
      }
    }
    [outfits[index], outfits[best]] = [outfits[best], outfits[index]];
    for (const piece of outfits[index].pieces) used.add(piece);
  }
  return end;
}

function getOutfitPage(outfits, start) {
  const page = outfits.slice(start, start + outfitsPerPage);
  if (start && page.length < outfitsPerPage) {
    page.push(...outfits.slice(0, outfitsPerPage - page.length));
  }
  return page;
}

function createOutfitButton(pieces, partial) {
  const content = document.createElement('span');
  if (pieces.length) {
    content.className = 'outfit-grid';
    if (partial) content.classList.add('outfit-grid-partial');
    for (const { item, image } of pieces) {
      const name = cleanDisplayName(item.display_name || item.name || item.id);
      const piece = document.createElement('span');
      piece.className = 'outfit-piece';
      piece.dataset.itemId = item.id;
      const photo = document.createElement('img');
      photo.alt = name;
      photo.src = withV(image);
      const caption = document.createElement('span');
      caption.textContent = name;
      caption.setAttribute('aria-hidden', 'true');
      piece.append(photo, caption);
      content.append(piece);
    }
  } else {
    content.className = 'outfit-message';
    const message = outfitItems === undefined ? 'outfitLoading' : outfitItems === null ? 'outfitError' : 'outfitEmpty';
    content.textContent = t(message);
  }
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'outfit-option';
  button.setAttribute('aria-haspopup', 'dialog');
  button.append(content);
  button.addEventListener('click', () => {
    outfitOpener = button;
    $('outfit-dialog-image').replaceChildren(content.cloneNode(true));
    outfitDialog.showModal();
  });
  return button;
}

function renderOutfit() {
  if ($('outfit-view').hidden) return;
  $('outfit-combination').textContent =
    `${outfitWeather.selectedOptions[0].textContent} · ${outfitOccasion.selectedOptions[0].textContent}`;
  outfitDataPromise ??= loadOutfitItems().then(items => {
    outfitItems = items;
  }, () => {
    outfitItems = null;
  }).then(renderOutfit);

  const combination = `${outfitWeather.value}/${outfitOccasion.value}`;
  if (!outfitResults || outfitCombination !== combination) {
    outfitCombination = combination;
    outfitPageStart = 0;
    outfitOrderedCount = 0;
    outfitResults = outfitItems ? findOutfits(outfitItems, outfitWeatherTags[outfitWeather.value],
      outfitOccasionTags[outfitOccasion.value]) : undefined;
  }
  const { outfits, fallback } = outfitResults ?? { outfits: [], fallback: [] };
  outfitCard.dataset.outfitCount = outfits.length;
  const refreshFallbackDialog = outfitDialog.open && !outfitCard.classList.contains('outfit-options');
  outfitCard.classList.toggle('outfit-options', outfits.length > 0);
  outfitSwap.hidden = outfits.length <= outfitsPerPage;
  if (!outfits.length) {
    const button = createOutfitButton(fallback, true);
    outfitCard.replaceChildren(button);
    if (refreshFallbackDialog) {
      outfitOpener = button;
      $('outfit-dialog-image').replaceChildren(button.firstElementChild.cloneNode(true));
    }
    return;
  }
  if (outfitPageStart >= outfitOrderedCount) {
    outfitOrderedCount = orderOutfitPage(outfits, outfitPageStart);
  }
  outfitCard.replaceChildren(...getOutfitPage(outfits, outfitPageStart)
    .map(({ pieces }) => createOutfitButton(pieces, false)));
}

outfitSwap.addEventListener('click', () => {
  if (outfitSwap.hidden) return;
  outfitPageStart += outfitsPerPage;
  if (outfitPageStart >= outfitResults.outfits.length) outfitPageStart = 0;
  renderOutfit();
});

function applyLang() {
  root.dataset.lang = lang;
  if (typeof languageTags !== 'undefined') root.lang = languageTags[lang];
  for (const select of languageSelects) select.value = lang;
  for (const el of document.querySelectorAll('[data-i18n]')) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll('[data-i18n-aria]')) el.setAttribute('aria-label', t(el.dataset.i18nAria));
  for (const el of document.querySelectorAll('[data-i18n-placeholder]')) el.placeholder = t(el.dataset.i18nPlaceholder);
  const storyTranslation = $('story-label-translation');
  storyTranslation.lang = root.lang;
  storyTranslation.hidden = !isChinese();
  $('related-heading').lang = root.lang;
  for (const update of catalogLabels) update();
  renderOutfit();
  root.classList.remove('i18n-pending');
}
applyLang();
outfitWeather.addEventListener('change', renderOutfit);
outfitOccasion.addEventListener('change', renderOutfit);
for (const select of languageSelects) {
  select.addEventListener('change', () => {
    lang = select.value;
    try { localStorage.setItem('collection-room-lang', lang); } catch {}
    const url = new URL(location.href);
    if (url.searchParams.has('lang')) {
      url.searchParams.set('lang', lang);
      history.replaceState(history.state, '', url);
    }
    applyLang();
    if (!catalog) return;
    const zoneView = $('zone-view');
    if (zoneView.hidden) activeZone = null;
    else if (activeZone) {
      const selected = zoneView.querySelector('.record-sleeve')?.dataset.itemId;
      renderZone(catalog.zones.find(zone => zone.id === activeZone), selected);
      if (opener?.matches('.record-details')) opener = zoneView.querySelector('.record-details');
      else if (opener?.dataset.itemId) opener = zoneView.querySelector(`.${opener.classList[0]}[data-item-id="${opener.dataset.itemId}"]`);
    }
    if (!$('search-view').hidden) {
      const hash = $('search-view').dataset.hash || '';
      const href = opener?.getAttribute('href');
      renderSearch(new URLSearchParams(hash.slice(hash.indexOf('?') + 1)).get('q') || '');
      if (href) opener = $('search-grid').querySelector(`[href="${href}"]`);
    }
    if (dialog.open && currentItem) fillDetail(currentItem);
  });
}
const newYork = { timeZone: 'America/New_York' };
const newYorkClock = new Intl.DateTimeFormat('en-GB', {
  ...newYork, hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
});
const homeDateFormats = Object.fromEntries(Object.entries(languageTags).map(([locale, tag]) => [
  locale, new Intl.DateTimeFormat(tag, {
    ...newYork, year: 'numeric', month: 'short', day: 'numeric', weekday: 'short',
  }),
]));
function updateHomeClock(now = new Date()) {
  const time = newYorkClock.format(now);
  const [hour, minute, second] = time.split(':').map(Number);
  $('home-hour').setAttribute('transform', `rotate(${(hour % 12) * 30 + minute / 2} 50 50)`);
  $('home-minute').setAttribute('transform', `rotate(${minute * 6 + second / 10} 50 50)`);
  $('home-second').setAttribute('transform', `rotate(${second * 6} 50 50)`);
  $('home-clock-label').textContent = `${t('newYorkTime')} · ${time}`;
}
function updateHomeCalendar(now = new Date()) {
  const formatter = homeDateFormats[lang];
  for (const { type, value } of formatter.formatToParts(now)) {
    if (type === 'month' || type === 'day' || type === 'weekday') $(`home-${type}`).textContent = value;
  }
  $('home-calendar-label').textContent = `${t('newYorkDate')} · ${formatter.format(now)}`;
}
const refreshHomeTime = () => {
  const now = new Date();
  updateHomeClock(now);
  updateHomeCalendar(now);
};
catalogLabels.push(refreshHomeTime);
refreshHomeTime();
setInterval(updateHomeClock, 1000);
setInterval(updateHomeCalendar, 60000);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) refreshHomeTime();
});
const homePendant = $('home-pendant');
function setHomeDark(dark) {
  document.body.classList.toggle('home-dark', dark);
  homePendant.setAttribute('aria-pressed', String(dark));
}
homePendant.addEventListener('click', () => {
  setHomeDark(!document.body.classList.contains('home-dark'));
});

const dialog = $('item-dialog');
let opener = null;
let imageRequest = 0;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const HANG = { spring: 8, damping: 1.1, max: 10, push: 0.2 };
const SKEW = { spring: 40, damping: 7, lag: 0.22, max: 2 };
const FLIP_MS = 650;
const FLIP_EASE = 'cubic-bezier(0.22, 1, 0.36, 1)';
const layersById = new Map();
let flipState = 'idle';
let closeQueued = false;  // kept for diagnostics only: a close during opening now interrupts instead of queueing
let flipAnim = null;      // the one running card flight (Web Animations)
let flipTimer = 0;        // wall-clock fallback that ends that flight
let ghost = null;         // visual stand-in that flies; the real dialog never moves
let veil = null;          // stand-in for the dialog backdrop while a closed card flies home
let originSnapshot = null;
let currentItem = null;
function invertTransform(from, to) {
  const sx = to.width ? from.width / to.width : 1;
  const sy = to.height ? from.height / to.height : 1;
  return `translate(${(from.left - to.left).toFixed(2)}px, ${(from.top - to.top).toFixed(2)}px) scale(${sx.toFixed(4)}, ${sy.toFixed(4)})`;
}
function originRectFor(trigger, item) {
  if (trigger?.classList.contains('list-item')) return trigger.getBoundingClientRect();
  if (trigger?.closest('#featured-grid, #featured-track')) return trigger.getBoundingClientRect();
  const scope = trigger?.closest('#zone-view') || $('hub-view');
  const layer = item?.id ? scope.querySelector(`[data-layer-item-id="${item.id}"] .layer`) || layersById.get(item.id) : null;
  if (layer) return layer.getBoundingClientRect();
  return trigger?.getBoundingClientRect() ?? null;
}
function clearFlipStyles() {
  stopFlip();
  dialog.style.transition = 'none';
  dialog.style.transform = '';
  dialog.style.opacity = '';
  dialog.style.willChange = '';
}
// v2.3.2 close fix. Before, the dialog itself flew (CSS transitions) and closing was a chain of deferred steps:
// a close asked for while the card was opening only set closeQueued and waited for the opening flight to end
// (transitionend or a 730 ms timer), then the closing flight ran and dialog.close() came from another
// transitionend/timer. When the page is starved (heavy parallel load) frames and timers are delayed by seconds
// while input still arrives, so after Esc / ✕ the dialog stayed open for seconds. Stray transitionend events
// of one flight could also end the next one, and the opening transition started in an unguarded rAF.
// Now the real dialog never moves: Esc / ✕ close it synchronously inside the input handler, and a ghost
// copy in the top layer plays the same flight (same keyframes, 650 ms, same easing). The ghost never takes
// pointer events, so the ✕ is clickable and stable from the first frame.
function removeGhost() {
  for (const el of [ghost, veil]) {
    if (!el) continue;
    try { el.hidePopover(); } catch (e) { /* not shown as popover */ }
    el.remove();
  }
  ghost = veil = null;
}
function stopFlip() {
  if (flipTimer) { window.clearTimeout(flipTimer); flipTimer = 0; }
  const anim = flipAnim;
  flipAnim = null;
  anim?.cancel();
  removeGhost();
}
function showOnTop(el) {
  el.setAttribute('aria-hidden', 'true');
  el.inert = true;
  el.popover = 'manual';
  document.body.append(el);
  try { el.showPopover(); } catch (e) { /* falls back to the fixed z-index layer */ }
}
function makeGhost(rect) {
  const g = document.createElement('div');
  g.className = 'card-ghost';
  const cs = getComputedStyle(dialog);
  for (const p of ['display', 'gridTemplateColumns', 'boxSizing', 'padding', 'borderTop', 'borderRight', 'borderBottom', 'borderLeft', 'borderRadius', 'background', 'color', 'boxShadow', 'font', 'lineHeight', 'letterSpacing']) g.style[p] = cs[p];
  Object.assign(g.style, {
    position: 'fixed', inset: 'auto', left: `${rect.left}px`, top: `${rect.top}px`, width: `${rect.width}px`, height: `${rect.height}px`,
    margin: '0', maxWidth: 'none', maxHeight: 'none', overflow: 'hidden', pointerEvents: 'none', transformOrigin: 'top left', zIndex: '2147483647'
  });
  for (const child of dialog.children) g.append(child.cloneNode(true));
  const brand = $('detail-brand');
  g.querySelectorAll('[id]').forEach((el) => {
    if (el.id === 'detail-brand') { el.style.fontSize = getComputedStyle(brand).fontSize; el.style.color = getComputedStyle(brand).color; }
    el.removeAttribute('id');
  });
  const closeButton = $('close-dialog');
  const ghostClose = g.querySelector('.close');
  if (ghostClose && closeButton.matches(':focus-visible')) {
    const fc = getComputedStyle(closeButton);
    Object.assign(ghostClose.style, { outline: fc.outline, outlineOffset: fc.outlineOffset });
  }
  g.querySelectorAll('[autofocus]').forEach((el) => el.removeAttribute('autofocus'));
  g.querySelectorAll('img').forEach((img) => { img.loading = 'eager'; });
  g.scrollTop = dialog.scrollTop;
  showOnTop(g);
  g.querySelector('.detail-copy').scrollTop = dialog.querySelector('.detail-copy').scrollTop;
  return g;
}
function fitGhost() {
  // Keep the flying copy aligned if the real card resizes.
  if (!ghost || flipState !== 'opening') return;
  const r = dialog.getBoundingClientRect();
  Object.assign(ghost.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
}
$('detail-image').addEventListener('load', fitGhost);
function syncGhostPhoto() {
  if (!ghost) return;
  const photo = $('detail-image');
  const img = ghost.querySelector('.detail-photo img');
  const status = ghost.querySelector('.detail-photo p');
  if (img) { img.sizes = photo.sizes; img.srcset = photo.srcset; img.src = photo.src; img.hidden = photo.hidden; }
  if (status) { status.hidden = $('photo-status').hidden; status.textContent = $('photo-status').textContent; }
  fitGhost();
}
function runFlip(target, keyframes, duration, done) {
  if (flipTimer) { window.clearTimeout(flipTimer); flipTimer = 0; }
  flipAnim?.cancel();
  const anim = target.animate(keyframes, { duration, easing: FLIP_EASE, fill: 'forwards' });
  flipAnim = anim;
  let finished = false;
  const finish = () => {
    if (finished || flipAnim !== anim) return;
    finished = true;
    if (flipTimer) { window.clearTimeout(flipTimer); flipTimer = 0; }
    done();
  };
  anim.finished.then(finish, () => {});  // a cancelled flight was superseded: nothing to do
  flipTimer = window.setTimeout(finish, duration + 80);
}
function openFlip(from) {
  const last = dialog.getBoundingClientRect();
  ghost = makeGhost(last);
  // v2.3.2 1px fix: until v2.3.1 the real dialog itself was animated, so it was rasterised as its own compositor
  // layer from its first frame (reduced motion: a filled opacity animation that stays on it; normal motion: the
  // transform/opacity transition, dropped when it ends). Text at fractional y (tag, brand, rule, story) snaps to
  // pixels differently with and without that layer, which moved the right column 1px. Keep the same layer state.
  dialog.style.willChange = reduceMotion.matches ? 'opacity' : 'transform, opacity';
  dialog.style.opacity = '0';  // the real card waits, in place and clickable, under its flying copy
  const frames = reduceMotion.matches
    ? [{ opacity: 0 }, { opacity: 1 }]
    : [{ transform: invertTransform(from, last), opacity: 0.4 }, { transform: 'none', opacity: 1 }];
  runFlip(ghost, frames, FLIP_MS, finishOpen);
}
function finishOpen() {
  if (!dialog.open || flipState !== 'opening') return;
  flipState = 'open';
  closeQueued = false;
  dialog.style.opacity = '';
  stopFlip();
  if (!reduceMotion.matches) dialog.style.willChange = '';  // as the old transition did when it ended
}
function openItem(item, trigger) {
  // v2.3 keyboard fix: dialog.close() dispatches 'close' asynchronously. A key press that lands
  // between the two used to see flipState === 'closing' and was ignored. Settle the close first.
  if (flipState !== 'idle' && !dialog.open) settleClose(false);  // closed elsewhere; its 'close' event is still queued
  if (flipState !== 'idle') return;
  stopFlip();  // a previous card may still be flying home
  opener = trigger;
  // Keep room cards on the existing history entry. Featured links push their own entry.
  cardReturnHash = null;
  if (item.zone && !$('zone-view').hidden) {
    const z = catalog.zones.find(z => z.id === item.zone);
    cardReturnHash = location.hash && location.hash !== `#/item/${item.id}` ? location.hash : zoneHash(z);
    // The entry is tagged so a later Forward onto it shows the zone only (v2.3.1).
    history.replaceState({ collectionCard: true }, '', `#/item/${item.id}`);
  }
  currentItem = item;
  originSnapshot = originRectFor(trigger, item);
  dialog.dataset.itemId = item.id;
  fillDetail(item);
  flipState = 'opening';
  closeQueued = false;
  const copy = dialog.querySelector('.detail-copy');
  dialog.showModal();
  copy.scrollTop = 0;
  document.body.classList.add('modal-open');
  updateBackToTop();
  dialog.classList.add('is-open');
  const origin = originSnapshot;
  if (!origin || origin.width < 2 || origin.height < 2) {
    clearFlipStyles();
    finishOpen();
    return;
  }
  ++flipGen;
  openFlip(origin);
}
function fillDetail(item) {
  const isRecord = item.category === 'records';
  const isMainRoom = item.category === 'main-room';
  const detailText = isMainRoom ? translate.bind(null, 'en') : t;
  dialog.lang = isMainRoom ? 'en' : root.lang;
  $('close-dialog').setAttribute('aria-label', detailText('close'));
  for (const id of ['story-label-translation']) {
    $(id).hidden = isMainRoom || !isChinese();
  }
  const unknownBrand = !isRecord && (!item.brand || item.brand === 'Unknown');
  const brandText = isRecord
    ? [item.artist, item.year, item.label, item.format].filter(Boolean).join(' · ')
    : unknownBrand ? (item.product ? '' : detailText('brand')) : item.brand;
  $('detail-brand').textContent = brandText;
  $('detail-brand').hidden = !brandText;
  $('detail-brand').lang = unknownBrand ? dialog.lang : contentLanguage(brandText);
  for (const [label, value] of [
    [detailText('official'), item.officialName],
    [detailText('series'), item.series],
    [detailText('year'), isRecord ? null : item.year],
    [detailText('size'), item.size],
    [detailText('itemCode'), item.product?.item_code],
  ]) {
    if (!value) continue;
    const detail = document.createElement('span');
    detail.lang = contentLanguage(String(value));
    detail.textContent = value;
    const caption = document.createElement('span');
    caption.lang = dialog.lang;
    caption.textContent = `${label} · `;
    if (!$('detail-brand').hidden) $('detail-brand').append(document.createElement('br'));
    $('detail-brand').append(caption, detail);
    $('detail-brand').hidden = false;
  }
  const toysRoom = item.zone === 'toys-a' ? catalog?.zones.find(zone => zone.id === item.zone) : null;
  const detailNumber = toysRoom ? String(toysRoom.items.length).padStart(3, '0') : item.number;
  const tentative = item.product?.confidence === 'likely' ? ' · ' + t('likelyMatch') : '';
  $('detail-id').textContent = `${item.id} / ${detailNumber}${tentative}`;
  $('detail-id').lang = tentative ? dialog.lang : 'en';
  const detailName = itemName(item);
  $('detail-name').textContent = detailName;
  $('detail-name').lang = item.names ? root.lang : contentLanguage(detailName);
  const categoryText = categoryLabel(item.category);
  const description = item.descriptions?.[lang];
  $('detail-category').textContent = description && description !== categoryText
    ? categoryText + ' · ' + description : categoryText;
  $('detail-category').lang = categoryLanguage();
  const pendingStory = typeof item.story !== 'string' || item.story === translate('zh-Hans', 'storyPending');
  $('detail-story').textContent = pendingStory ? detailText('storyPending') : item.story;
  $('detail-story').lang = pendingStory ? dialog.lang : contentLanguage(item.story);
  const photo = $('detail-image');
  const status = $('photo-status');
  const request = ++imageRequest;
  for (const figure of $('detail-photo').querySelectorAll('.record-photo-link')) figure.remove();
  if (isRecord) {
    for (const [images, label, className] of [
      [item.disc_images, t('disc'), 'disc'],
      [item.back_images, t('backPhoto'), 'back'],
    ]) {
      const path = images?.at(-1)?.src;
      if (!isSafePath(path)) continue;
      const link = document.createElement('a');
      link.className = `record-photo-link record-photo-${className}`;
      link.href = withV(path);
      link.textContent = label;
      link.target = '_blank';
      link.rel = 'noopener';
      $('detail-photo').append(link);
    }
  }
  photo.hidden = true;
  photo.alt = itemName(item);
  status.hidden = false;
  const details = item.detail_images;
  const cards = item.card_images;
  const sources = details?.length ? details : cards;
  const source = details?.find(image => image.width === 800)?.src || details?.[0]?.src || cards?.[1]?.src || cards?.[0]?.src || item.image;
  const unavailable = detailText('unavailableForItem', detailText('unavailable'), itemName(item));
  status.textContent = isRecord && !source ? t('coming') : unavailable;
  if (source) {
    status.textContent = detailText('loading');
    const loader = new Image();
    loader.onload = () => {
      if (request !== imageRequest) return;
      photo.sizes = loader.sizes;
      photo.srcset = loader.srcset;
      photo.src = withV(source);
      photo.hidden = false;
      status.hidden = true;
      syncGhostPhoto();
    };
    loader.onerror = () => {
      if (request !== imageRequest) return;
      status.textContent = unavailable;
      syncGhostPhoto();
    };
    loader.sizes = '(max-width: 650px) 96vw, (max-width: 1250px) 55vw, 690px';
    loader.srcset = sources?.length ? srcset(sources) : `${withV(source)} 800w`;
    loader.src = withV(source);
  } else {
    syncGhostPhoto();
  }
  renderRelated(item);
}
function renderRelated(item) {
  const key = value => String(value ?? '').trim().toLowerCase();
  const attributes = [['series', 4], ['brand', 3], ['category', 2], ['year', 1]]
    .map(([field, weight]) => ({ field, weight, value: key(item[field]) }))
    .filter(({ value }) => value && value !== 'unknown');
  const start = catalog.items.findIndex(entry => entry.id === item.id) + 1;
  const candidates = catalog.items.slice(start).concat(catalog.items.slice(0, start))
    .filter(entry => entry.id !== item.id && (entry.detail_images?.length || entry.card_images?.length));
  const picks = candidates
    .map((entry, order) => ({
      entry,
      order,
      score: attributes.reduce((total, { field, weight, value }) =>
        total + (key(entry[field]) === value ? weight : 0), 0),
    }))
    // A score of 1 means only the year matches.
    .filter(({ score }) => score > 1)
    .sort((a, b) => b.score - a.score || a.order - b.order)
    .slice(0, 4)
    .map(({ entry }) => entry);
  const list = $('detail-related-list');
  list.replaceChildren();
  $('detail-related').hidden = !picks.length;
  for (const entry of picks) {
    const li = document.createElement('li');
    const button = makeButton('', () => {
      currentItem = entry;
      dialog.dataset.itemId = entry.id;
      fillDetail(entry);
      dialog.querySelector('.detail-copy').scrollTop = 0;
      dialog.scrollTop = 0;
      if (location.hash === `#/item/${item.id}`) history.replaceState(history.state, '', `#/item/${entry.id}`);
      $('detail-name').focus({preventScroll:true});
    }, 'related-item');
    button.dataset.itemId = entry.id;
    button.setAttribute('aria-label', cleanDisplayName(entry.names?.[lang] || entry.name || entry.display_name || entry.id));
    const image = document.createElement('img');
    image.alt = '';
    image.loading = 'lazy';
    const source = entry.detail_images?.find(photo => photo.width === 400)
      || entry.card_images?.find(photo => photo.width === 400) || entry.card_images?.[0] || entry.detail_images[0];
    image.src = withV(source.src);
    button.append(image);
    li.append(button);
    list.append(li);
  }
}
function requestClose() {
  if (flipState === 'idle' || flipState === 'closing') return;
  if (!dialog.open) { settleClose(true); return; }
  if ((history.state?.featuredCard || history.state?.atlasCard) && location.hash === `#/item/${currentItem.id}`) {
    flipState = 'closing';
    history.back();
    return;
  }
  const last = dialog.getBoundingClientRect();  // the real dialog is never transformed
  const origin = originRectFor(opener, currentItem) || originSnapshot;
  const backdrop = Number(getComputedStyle(dialog, '::backdrop').opacity);
  // Build the flight first (it needs the open dialog's layout), then close for real, synchronously.
  let from = { transform: 'none', opacity: 1 };
  let duration = FLIP_MS;
  let g = null;
  if (flipState === 'opening' && ghost && flipAnim) {
    // Opening is interrupted, not waited for: fly back from where the copy is now, as fast as it came.
    const cs = getComputedStyle(ghost);
    from = { transform: cs.transform, opacity: Number(cs.opacity) };
    duration = Math.max(0, Math.min(FLIP_MS, Number(flipAnim.currentTime) || 0));
    flipAnim.cancel();
    flipAnim = null;
    g = ghost;
    ghost = null;
  } else {
    stopFlip();
    g = makeGhost(last);
  }
  flipState = 'closing';
  closeQueued = false;
  dialog.classList.remove('is-open');
  dialog.close();
  settleClose(true);  // URL, focus and state are restored now; the queued 'close' event finds nothing to do
  const animate = duration >= 17 && (reduceMotion.matches || (origin && origin.width >= 2 && origin.height >= 2));
  if (!animate) {
    try { g.hidePopover(); } catch (e) { /* not shown as popover */ }
    g.remove();
    return;
  }
  if (!reduceMotion.matches && backdrop > 0) {
    veil = document.createElement('div');
    veil.className = 'card-veil';
    Object.assign(veil.style, { position: 'fixed', inset: '0', width: 'auto', height: 'auto', margin: '0', padding: '0', border: '0', background: '#25271f99', pointerEvents: 'none', zIndex: '2147483646' });
    showOnTop(veil);
    veil.animate([{ opacity: backdrop }, { opacity: 0 }], { duration, easing: FLIP_EASE, fill: 'forwards' });
    if (g.matches(':popover-open')) { g.hidePopover(); g.showPopover(); }  // keep the card above its veil
  }
  ghost = g;
  const frames = reduceMotion.matches
    ? [{ opacity: from.opacity }, { opacity: 0 }]
    : [from, { transform: invertTransform(origin, last), opacity: 0.4 }];
  runFlip(g, frames, duration, removeGhost);
}
$('close-dialog').addEventListener('click', (event) => {
  event.preventDefault();
  requestClose();
});
function isBackdropClick(event, modal) {
  if (event.target !== modal) return false;
  const { left, right, top, bottom } = modal.getBoundingClientRect();
  return event.clientX < left || event.clientX > right || event.clientY < top || event.clientY > bottom;
}
dialog.addEventListener('click', event => {
  if (isBackdropClick(event, dialog)) requestClose();
});
dialog.addEventListener('cancel', (event) => {
  event.preventDefault();
  requestClose();
});
let cardReturnHash = null, flipGen = 0;
function settleClose(restoreFocus = true) {
  if (flipState === 'idle' && !currentItem) return;  // already settled (idempotent)
  flipGen++;  // invalidate any pending open/close animation callbacks
  // Synchronous URL restore (no history.back()): the zone URL comes back before any later click runs.
  if (!routing && cardReturnHash && currentItem && location.hash === `#/item/${currentItem.id}`) history.replaceState(null, '', cardReturnHash);
  cardReturnHash = null;
  routing = false;
  imageRequest++;
  document.body.classList.remove('modal-open');
  updateBackToTop();
  dialog.classList.remove('is-open');
  clearFlipStyles();
  flipState = 'idle';
  closeQueued = false;
  originSnapshot = null;
  currentItem = null;
  // Only return focus when it is not already somewhere the user chose (never steal a re-focus).
  const active = document.activeElement;
  if (restoreFocus && (!active || active === document.body || dialog.contains(active))) opener?.focus({preventScroll:true});
}
// A 'close' event that arrives after the card was already settled and a new card opened is stale.
dialog.addEventListener('close', () => { if (!dialog.open) settleClose(true); });
const ASSET_V = '20261225-zombie-photo';
function withV(url) {
  if (typeof url !== 'string' || !url) return url;
  if (/[?&]v=/.test(url)) return url;
  return url + (url.includes('?') ? '&' : '?') + 'v=' + ASSET_V;
}
function isSafePath(value) {
  return typeof value === 'string' && value && !/^(?:[/\\]|[a-z][a-z\d+.-]*:)/i.test(value) && !value.includes(':') && !value.includes('\\') && !value.split('/').includes('..');
}
function validateRect(rect, label) {
  for (const key of ['left', 'top', 'width', 'height']) {
    const value = rect?.[key];
    if (!Number.isFinite(value) || value < 0 || value > 100 || (['width', 'height'].includes(key) && value === 0)) {
      throw new Error(`Invalid ${label} ${key}`);
    }
  }
}
function validateItem(item) {
  if (!isSafePath(item.image)) throw new Error('Image must be a same-site relative path');
  validateRect(item.hotspot, 'hotspot');
  if (item.hotspot.clip !== undefined && !(Array.isArray(item.hotspot.clip) && item.hotspot.clip.length >= 3 && item.hotspot.clip.every((p) => Array.isArray(p) && p.length === 2 && p.every((v) => Number.isFinite(v) && v >= 0 && v <= 100)))) throw new Error('Invalid hotspot clip');
  if (typeof item.number !== 'string' || !/^\d{3}$/.test(item.number)) throw new Error('Invalid item number');
  if (item.layer) {
    if (!isSafePath(item.layer.image)) throw new Error('Layer image must be a same-site relative path');
    validateRect(item.layer, 'layer');
    if (!Number.isFinite(item.layer.pivotX) || !Number.isFinite(item.layer.pivotY)) throw new Error('Invalid layer pivot');
    if (item.layer.motion !== 'hang' && item.layer.motion !== 'rest') throw new Error('Invalid layer motion');
  }
}
function createLayer(item, container = $('layers')) {
  const wrap = document.createElement('div');
  wrap.className = 'layer-wrap';
  wrap.dataset.layerItemId = item.id;
  if (Number.isFinite(item.layer.zIndex)) wrap.style.zIndex = item.layer.zIndex;
  for (const key of ['left', 'top', 'width', 'height']) wrap.style[key] = `${item.layer[key]}%`;
  const layer = document.createElement('img');
  layer.className = 'layer';
  layer.src = withV(item.layer.image);
  layer.alt = '';
  layer.draggable = false;
  layer.style.transformOrigin = `${item.layer.pivotX}% ${item.layer.pivotY}%`;
  if (item.layer.motion !== 'hang') layer.classList.add('layer-rest');
  wrap.append(layer);
  container.append(wrap);
  if (item.layer.fallback) wrap.classList.add('layer-fallback');
  layer.srcset = `${withV(item.layer.image)} 1x`;
  layer.sizes = '(max-width: 700px) 100vw, 92vw';
  layer._wrap = wrap;
  layersById.set(item.id, layer);
  return layer;
}
function setLayerGlow(layer, glowing) {
  const wrap = layer?._wrap;
  if (!wrap) return;
  wrap.classList.toggle('is-glow', glowing);
}
function segmentHitsRect(x0, y0, x1, y1, rect, pad) {
  const left = rect.left - pad, right = rect.right + pad, top = rect.top - pad, bottom = rect.bottom + pad;
  const dx = x1 - x0, dy = y1 - y0;
  let tMin = 0, tMax = 1;
  const clips = [[-dx, x0 - left], [dx, right - x0], [-dy, y0 - top], [dy, bottom - y0]];
  for (const [p, q] of clips) {
    if (p === 0) {
      if (q < 0) return false;
      continue;
    }
    const t = q / p;
    if (p < 0) {
      if (t > tMax) return false;
      tMin = Math.max(tMin, t);
    } else {
      if (t < tMin) return false;
      tMax = Math.min(tMax, t);
    }
  }
  return tMin <= tMax;
}
function attachHang(layer) {
  const state = { angle: 0, vel: 0, skew: 0, skewVel: 0, raf: 0, time: 0, pressed: false };
  const apply = () => {
    if (reduceMotion.matches) {
      layer.style.transform = '';
      return;
    }
    const settled = Math.abs(state.angle) < 0.02 && Math.abs(state.vel) < 0.05 && Math.abs(state.skew) < 0.02 && !state.pressed;
    if (settled) {
      layer.style.transform = '';
      state.angle = state.vel = state.skew = state.skewVel = 0;
      return false;
    }
    const scale = state.pressed ? 0.98 : 1;
    const skew = Math.max(-SKEW.max, Math.min(SKEW.max, state.skew));
    layer.style.transform = `rotate(${state.angle.toFixed(3)}deg) skewX(${skew.toFixed(3)}deg)${scale === 1 ? '' : ` scale(${scale})`}`;
    return true;
  };
  const step = (now) => {
    const dt = Math.min((now - state.time) / 1000, 1 / 30);
    state.time = now;
    state.vel += (-HANG.spring * state.angle - HANG.damping * state.vel) * dt;
    state.angle += state.vel * dt;
    state.angle = Math.max(-HANG.max, Math.min(HANG.max, state.angle));
    const target = Math.max(-SKEW.max, Math.min(SKEW.max, state.vel * SKEW.lag));
    state.skewVel += (SKEW.spring * (target - state.skew) - SKEW.damping * state.skewVel) * dt;
    state.skew += state.skewVel * dt;
    if (apply()) state.raf = requestAnimationFrame(step);
    else state.raf = 0;
  };
  const kick = () => {
    if (reduceMotion.matches) return;
    if (!state.raf) {
      state.time = performance.now();
      state.raf = requestAnimationFrame(step);
    }
  };
  const impulse = (dx, dtMs) => {
    if (reduceMotion.matches) return;
    const speed = Math.abs(dx) / Math.max(dtMs / 1000, 0.001);
    state.vel -= dx * (layer._wrap?.classList.contains('layer-fallback') ? 0.25 : 1) * HANG.push * Math.min(1, 0.3 + speed / 900);
    state.vel = Math.max(-HANG.max, Math.min(HANG.max, state.vel));
    kick();
  };
  const setPressed = (pressed) => {
    state.pressed = pressed;
    if (!apply()) return;
    kick();
  };
  return { layer, state, impulse, setPressed };
}
function setupMotion(entries, surface) {
  const hang = [];
  const rest = [];
  for (const entry of entries) {
    if (!entry.layer || !entry.item.layer) continue;
    if (entry.item.layer.motion === 'hang') hang.push({ ...entry, spring: attachHang(entry.layer) });
    else rest.push(entry);
  }
  const setRest = (entry, className, on) => {
    if (reduceMotion.matches) return;
    entry.layer.classList.toggle(className, on);
  };
  const syncGlow = (entry) => {
    const focused = entry.hotspot.matches(':focus-visible');
    const hovered = entry.hotspot.matches(':hover');
    setLayerGlow(entry.layer, hovered || focused);
  };
  for (const entry of entries) {
    if (!entry.layer) continue;
    entry.hotspot.addEventListener('pointerenter', () => syncGlow(entry));
    entry.hotspot.addEventListener('pointerleave', () => syncGlow(entry));
    entry.hotspot.addEventListener('focus', () => syncGlow(entry));
    entry.hotspot.addEventListener('blur', () => syncGlow(entry));
  }
  for (const entry of rest) {
    entry.hotspot.addEventListener('pointerenter', () => setRest(entry, 'is-hover', true));
    entry.hotspot.addEventListener('pointerleave', () => {
      setRest(entry, 'is-hover', false);
      setRest(entry, 'is-press', false);
    });
    entry.hotspot.addEventListener('pointerdown', () => setRest(entry, 'is-press', true));
    entry.hotspot.addEventListener('pointerup', () => setRest(entry, 'is-press', false));
    entry.hotspot.addEventListener('pointercancel', () => setRest(entry, 'is-press', false));
  }
  for (const entry of hang) {
    entry.hotspot.addEventListener('pointerdown', () => entry.spring.setPressed(true));
    entry.hotspot.addEventListener('pointerup', () => entry.spring.setPressed(false));
    entry.hotspot.addEventListener('pointerleave', () => entry.spring.setPressed(false));
    entry.hotspot.addEventListener('pointercancel', () => entry.spring.setPressed(false));
  }
  let last = null;
  surface.addEventListener('pointermove', (event) => {
    if (event.pointerType === 'touch' || reduceMotion.matches) {
      last = { x: event.clientX, y: event.clientY, t: event.timeStamp };
      return;
    }
    const prev = last;
    last = { x: event.clientX, y: event.clientY, t: event.timeStamp };
    if (!prev || event.timeStamp - prev.t > 150) return;
    for (const entry of hang) {
      const rect = entry.layer.getBoundingClientRect();
      if (!segmentHitsRect(prev.x, prev.y, last.x, last.y, rect, 6)) continue;
      entry.spring.impulse(last.x - prev.x, event.timeStamp - prev.t);
    }
  }, { passive: true });
  surface.addEventListener('pointerleave', () => { last = null; });
}
let routing = false;
let catalog = null;
let activeZone = null;
const srcset = (images) => [...new Map(images.map(i => [i.width, i])).values()].map(i => `${withV(i.src)} ${i.width}w`).join(', ');
const isBilingualRoom = id => id === 'main-room' || id === 'objects' || id === 'rugs';
const roomLabels = {
  'main-room': { ja: 'メインルーム', ko: '메인 룸' },
  'jackets': { ja: 'ジャケット', ko: '재킷' },
  'shirts': { ja: 'シャツ', ko: '셔츠' },
  'tshirts': { ja: 'Tシャツ', ko: '티셔츠' },
  'bottoms': { ja: 'ボトムス', ko: '하의' },
  'dresses': { ja: 'ワンピース', ko: '원피스' },
  'sweaters': { ja: 'セーター', ko: '스웨터' },
  'hoodies': { ja: 'パーカー', ko: '후드티' },
  'bags': { ja: 'バッグ', ko: '가방' },
  'totes': { ja: 'トートバッグ', ko: '토트백' },
  'accessories': { ja: 'アクセサリー', ko: '액세서리' },
  'shoes': { ja: '靴', ko: '신발' },
  'hats': { ja: '帽子', ko: '모자' },
  'toys': { ja: 'おもちゃ', ko: '장난감' },
  'posters': { ja: 'ポスター', ko: '포스터' },
  'records': { ja: 'レコード', ko: '음반' },
  'objects': { ja: 'インテリア小物', ko: '인테리어 소품' },
  'rugs': { ja: 'ラグ', ko: '러그' },
};
const traditionalCategoryLabels = {
  bottoms: '下裝',
  rugs: '地毯',
  'main-room': '主房間',
  shirts: '襯衫',
  dresses: '連身裙',
  sweaters: '針織衫',
  hoodies: '帽T',
  accessories: '配飾',
  posters: '海報',
  objects: '擺件',
};
const categoryLanguage = () => root.lang;
function itemName(item) {
  return item.names?.[lang] || item.display_name || item.name || item.id;
}
function localizedCategoryLabel(category) {
  if (category.labels?.[lang]) return category.labels[lang];
  if (lang === 'zh-Hans') return category.label;
  if (lang === 'zh-Hant') return traditionalCategoryLabels[category.id] || category.label;
  return roomLabels[category.id]?.[lang] || category.label_en;
}
function bindCategoryLabel(node, category) {
  bindLabel(node, () => {
    node.lang = categoryLanguage();
    return localizedCategoryLabel(category);
  });
}
const categoryLabel = id => {
  const category = catalog?.categories.find(c => c.id === id);
  if (!category) return id;
  return localizedCategoryLabel(category);
};
function contentLanguage(text) {
  if (/\p{Script=Hiragana}|\p{Script=Katakana}/u.test(text)) return 'ja';
  if (/\p{Script=Hangul}/u.test(text)) return 'ko';
  if (/\p{Script=Han}/u.test(text)) return 'zh-CN';
  return 'en';
}
function itemCategoryLabel(item) {
  if (catalog) {
    const fromCat = catalog.items.find(i => i.id === item.id);
    const id = (fromCat || item).category;
    return categoryLabel(id);
  }
  return item.category || '';
}
const mobileNames = window.matchMedia('(max-width: 650px)');
// Phones: names use at most two lines. Shrink the font one pixel at a time (not below minPx);
// only if that is still not enough, clamp to two lines with an ellipsis. The full name stays in
// the DOM (and in a title) so nothing is rewritten.
function fitName(el, minPx, maxLines = 2) {
  if (!el) return;
  el.style.fontSize = ''; el.classList.remove('name-clamped'); el.removeAttribute('title');
  if (!mobileNames.matches || !el.textContent) return;
  const lines = () => { const cs = getComputedStyle(el); const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.25; return Math.round(el.offsetHeight / lh); };
  let fs = parseFloat(getComputedStyle(el).fontSize);
  while (lines() > maxLines && fs > minPx) { fs = Math.max(minPx, fs - 1); el.style.fontSize = `${fs}px`; }
  if (lines() > maxLines) { el.classList.add('name-clamped'); el.title = el.textContent; }
}
function fitListNames(root) { for (const el of root.querySelectorAll('.list-item .item-name')) fitName(el, 13); }
let fitTimer = 0;
function refitNames() {
  clearTimeout(fitTimer);
  fitTimer = setTimeout(() => { const v = $('zone-view'); if (v && !v.hidden) fitListNames(v); }, 120);
}
window.addEventListener('resize', refitNames);
mobileNames.addEventListener?.('change', refitNames);
function fillListButton(button, item) {
  button.replaceChildren();
  button.type = 'button';
  button.className = 'list-item';
  button.setAttribute('aria-haspopup', 'dialog');
  button.dataset.itemId = item.id;
  const name = itemName(item);
  const rows = [
    ['number', item.number, null],
    ['item-name', name, item.names ? root.lang : contentLanguage(name)],
  ];
  if (item.category !== 'main-room') rows.push(['item-category', itemCategoryLabel(item), categoryLanguage()]);
  for (const [className, text, lang] of rows) {
    const span = document.createElement('span');
    span.className = className;
    if (lang) span.lang = lang;
    span.textContent = text;
    button.append(span);
  }
}
function makeButton(text, action, className = '') {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.className = className; b.addEventListener('click', action); return b;
}
function zoneHash(z) { return `#/${z.category}/${z.letter}`; }

function inflateRect(rect, minSize) {
  const w = Math.max(rect.width, minSize);
  const h = Math.max(rect.height, minSize);
  const cx = rect.left + rect.width / 2;
  const cy = rect.top + rect.height / 2;
  return { left: cx - w / 2, top: cy - h / 2, right: cx + w / 2, bottom: cy + h / 2 };
}
function pickHotspotAt(clientX, clientY, hotspotEls, minSize = 44) {
  const top = document.elementFromPoint(clientX, clientY);
  const direct = top && top.closest ? top.closest('.hotspot') : null;
  if (direct && hotspotEls.includes(direct)) return direct;
  let best = null, bestD = Infinity;
  for (const el of hotspotEls) {
    const r = el.getBoundingClientRect();
    const box = inflateRect(r, minSize);
    if (clientX < box.left || clientX >= box.right || clientY < box.top || clientY >= box.bottom) continue;
    const dx = clientX < r.left ? r.left - clientX : clientX >= r.right ? clientX - r.right : 0;
    const dy = clientY < r.top ? r.top - clientY : clientY >= r.bottom ? clientY - r.bottom : 0;
    const d = Math.hypot(dx, dy);
    if (d < bestD) { bestD = d; best = el; }
  }
  return best;
}
let openShelfItem;
function renderRecordShelf(view, zone, selected) {
  const itemsById = new Map(catalog.items.map(item => [item.id, item]));
  const items = zone.items.map(id => itemsById.get(id));
  const room = document.createElement('div');
  room.className = 'record-room';
  room.innerHTML = `
    <div class="record-display"></div>
    <div class="record-shelf"><ul class="record-spines" aria-label="${t('shelf')}"></ul></div>
    <div class="record-turntable" aria-hidden="true">
      <div class="record-platter"></div>
      <div class="record-tonearm"><span></span></div>
    </div>
    <section class="record-info" aria-labelledby="record-now-playing">
      <h2 id="record-now-playing">${t('playing')}</h2>
      <p class="record-id" role="status"></p>
      <dl></dl>
    </section>`;

  const row = room.querySelector('.record-spines');
  const info = room.querySelector('.record-info');
  const recordId = info.querySelector('.record-id');
  const metadata = info.querySelector('dl');
  const fields = [
    ['title', t('recordTitle')], ['artist', t('artist')], ['year', t('year')], ['label', t('label')], ['format', t('format')],
  ].map(([key, label]) => {
    const name = document.createElement('dt');
    name.textContent = label;
    const value = document.createElement('dd');
    metadata.append(name, value);
    return [key, label, value];
  });
  let featured;
  let selectedSpine;
  let tabbableSpine;
  const sleeve = makeButton('', () => openItem(featured, sleeve), 'record-sleeve');
  const details = makeButton(t('details'), () => openItem(featured, details), 'record-details');
  for (const button of [sleeve, details]) button.setAttribute('aria-haspopup', 'dialog');
  room.querySelector('.record-display').append(sleeve);
  info.append(details);

  const spines = items.map((item, index) => {
    const slot = document.createElement('li');
    const button = makeButton(item.number, () => select(index), 'record-spine');
    button.dataset.itemId = item.id;
    button.setAttribute('aria-label', item.title ? `${item.number} · ${item.title}` : `${t('record')} ${item.number}`);
    button.setAttribute('aria-pressed', 'false');
    button.tabIndex = -1;
    button.style.setProperty('--record-number', Number(item.number));
    slot.append(button);
    row.append(slot);
    return button;
  });

  function moveTabStop(button) {
    if (tabbableSpine) tabbableSpine.tabIndex = -1;
    tabbableSpine = button;
    button.tabIndex = 0;
    const shelf = row.getBoundingClientRect();
    const spine = button.getBoundingClientRect();
    const inset = 8;
    const left = Math.min(0, spine.left - shelf.left - inset);
    const right = Math.max(0, spine.right - shelf.right + inset);
    if (left || right) row.scrollBy({ left: left || right, behavior: 'instant' });
  }

  function addPhoto(surface, photos) {
    if (!photos?.length) return;
    const image = document.createElement('img');
    image.alt = '';
    image.sizes = '(max-width: 650px) 57vw, 328px';
    image.srcset = srcset(photos);
    image.src = withV(photos[0].src);
    surface.append(image);
  }

  function select(index) {
    const item = items[index];
    const button = spines[index];
    moveTabStop(button);
    if (featured === item) return;
    selectedSpine?.setAttribute('aria-pressed', 'false');
    selectedSpine = button;
    button.setAttribute('aria-pressed', 'true');
    featured = item;
    sleeve.dataset.itemId = item.id;
    sleeve.setAttribute('aria-label', `${t('details')} · ${item.title || item.id}`);
    recordId.textContent = item.id;
    for (const [key, label, value] of fields) {
      value.textContent = item[key] || `${label}${t('pending')}`;
      value.classList.toggle('record-pending', !item[key]);
      value.lang = item[key] ? contentLanguage(value.textContent) : root.lang;
    }

    const disc = document.createElement('span');
    disc.className = 'record-disc';
    disc.setAttribute('aria-hidden', 'true');
    addPhoto(disc, item.disc_images);
    const cover = document.createElement('span');
    cover.className = 'record-cover';
    if (item.card_images?.length) {
      addPhoto(cover, item.card_images);
    } else {
      const number = document.createElement('span');
      number.className = 'record-cover-number';
      number.textContent = item.number;
      const pending = document.createElement('span');
      pending.className = 'record-cover-pending';
      pending.textContent = t('photoPending');
      cover.append(number, pending);
    }
    sleeve.replaceChildren(cover);
    sleeve.previousElementSibling?.remove();
    sleeve.before(disc);
  }

  row.addEventListener('keydown', event => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    const index = spines.indexOf(event.target);
    if (index === -1) return;
    event.preventDefault();
    const next = index + (event.key === 'ArrowRight' ? 1 : -1);
    const button = spines[Math.max(0, Math.min(spines.length - 1, next))];
    moveTabStop(button);
    button.focus({ preventScroll: true });
  });

  view.append(room);
  select(Math.max(0, zone.items.indexOf(selected || 'records-001')));
  return item => {
    select(items.indexOf(item));
    openItem(item, sleeve);
  };
}

function renderRoomSwitcher(category) {
  const rooms = catalog.categories;
  const index = rooms.findIndex(room => room.id === category);
  const nav = document.createElement('nav');
  nav.className = 'room-switcher';
  nav.lang = root.lang;
  nav.setAttribute('aria-label', t('navigation'));
  const select = document.createElement('select');
  select.setAttribute('aria-label', t('switchRoom'));
  for (const room of rooms) select.add(new Option(localizedCategoryLabel(room), room.id));
  select.value = category;
  select.addEventListener('change', () => {
    keyboardRoomLink = select;
    location.hash = `#/${select.value}`;
  });
  for (const [step, key, arrow, relation] of [[-1, 'prevRoom', '←', 'prev'], [1, 'nextRoom', '→', 'next']]) {
    const room = rooms[(index + step + rooms.length) % rooms.length];
    const link = document.createElement('a');
    link.href = `#/${room.id}`;
    link.rel = relation;
    link.setAttribute('aria-label', `${t(key)} · ${localizedCategoryLabel(room)}`);
    link.textContent = arrow;
    nav.append(link);
    if (step < 0) nav.append(select);
  }
  const overview = document.createElement('a');
  overview.href = '#/overview';
  overview.textContent = t('overview');
  nav.append(overview);
  return nav;
}

function renderZone(zone, selected) {
  activeZone = zone.id;
  const view = $('zone-view'); view.replaceChildren();
  view.dataset.category = zone.category;
  view.dataset.zoneId = zone.id;
  const isMainRoom = zone.category === 'main-room';
  view.lang = root.lang;
  const nav = document.createElement('nav'); nav.className = 'zone-nav'; nav.setAttribute('aria-label', t('navigation'));
  const home = document.createElement('a'); home.href = '#/'; home.className = 'zone-back';
  const backMark = document.createElement('span'); backMark.setAttribute('aria-hidden', 'true'); backMark.textContent = t('backArrow');
  home.append(backMark, document.createTextNode(t('home'))); nav.append(home);
  const title = document.createElement('h1');
  title.tabIndex = -1;
  const siblings = catalog.zones.filter(z => z.category === zone.category);
  const roomTitle = isMainRoom || (isBilingualRoom(zone.category) && siblings.length === 1) ? categoryLabel(zone.category) : `${categoryLabel(zone.category)} · ${zone.letter.toUpperCase()}`;
  title.lang = categoryLanguage();
  title.append(document.createTextNode(roomTitle));
  const count = document.createElement('small'); count.className = 'zone-count'; count.textContent = t('objectCount', zone.items.length);
  count.lang = view.lang;
  title.append(count); nav.append(title); view.append(nav, renderRoomSwitcher(zone.category));
  if (zone.layout === 'record-wall') {
    openShelfItem = renderRecordShelf(view, zone, selected);
    return;
  }
  if (!isMainRoom && (!isBilingualRoom(zone.category) || siblings.length > 1)) {
    const tabs = document.createElement('nav'); tabs.className = 'zone-tabs';
    tabs.setAttribute('aria-label', isBilingualRoom(zone.category) ? categoryLabel(zone.category) : t('zones'));
    const index = siblings.indexOf(zone);
    const prev = makeButton(t('prevZone'), () => { location.hash = zoneHash(siblings[index - 1]); }, 'zone-tab-prev'); prev.disabled = index === 0; tabs.append(prev);
    prev.setAttribute('aria-label', t('prevZoneLabel'));
    const letters = document.createElement('div'); letters.className = 'zone-tab-letters';
    for (const z of siblings) { const a = document.createElement('a'); a.href = zoneHash(z); a.textContent = z.letter.toUpperCase(); if (z === zone) a.setAttribute('aria-current', 'page'); letters.append(a); }
    tabs.append(letters);
    const next = makeButton(t('nextZone'), () => { location.hash = zoneHash(siblings[index + 1]); }, 'zone-tab-next'); next.disabled = index === siblings.length - 1; tabs.append(next); view.append(tabs);
    next.setAttribute('aria-label', t('nextZoneLabel'));
    const currentLetter = letters.querySelector('[aria-current]');
    if (currentLetter) requestAnimationFrame(() => {
      letters.scrollLeft = currentLetter.offsetLeft - (letters.clientWidth - currentLetter.offsetWidth) / 2;
    });
  }
  const painting = zone.images?.[1] || zone.images?.[0];
  const hasLayout = painting && zone.has_layout;
  const note = document.createElement('p'); note.className = 'list-note'; note.textContent = hasLayout ? t('hint') : t('listHint');
  if (!isMainRoom) view.append(note);
  let room, layers, hotspots;
  if (painting) {
    room = document.createElement('div'); room.className = 'room zone-room'; room.style.setProperty('--room-aspect', zone.aspect);
    const stage = document.createElement('div'); stage.className = 'room-stage';
    const image = document.createElement('img'); image.src = withV(painting.src); image.srcset = srcset(zone.images); image.sizes = '(max-width: 1043px) 92vw, 960px'; image.width = zone.natural_size[0]; image.height = zone.natural_size[1]; image.alt = roomTitle; stage.append(image);
    layers = document.createElement('div'); layers.className = 'zone-layers'; layers.setAttribute('aria-hidden','true'); stage.append(layers);
    hotspots = document.createElement('div'); hotspots.className = 'zone-hotspots'; stage.append(hotspots);
    room.append(stage); view.append(room);
    room.addEventListener('click', (event) => {
      if (event.target.closest('.hotspot')) return;
      const pick = pickHotspotAt(event.clientX, event.clientY, [...hotspots.querySelectorAll('.hotspot')]);
      if (pick) pick.click();
    });
  }
  const list = document.createElement('ul'); list.className = 'zone-item-list'; view.append(list);
  const entries = [];
  for (const id of zone.items) {
    const item = catalog.items.find(i => i.id === id); let hotspot = null;
    const layer = layers && item.layer ? createLayer(item, layers) : null;
    if (hotspots && item.hotspot) {
      hotspot = makeButton('', () => openItem(item, hotspot), 'hotspot'); hotspot.dataset.itemId = id; hotspot.setAttribute('aria-label', isMainRoom && id === 'poster-019' ? t('pendantDetail') : itemName(item)); hotspot.setAttribute('aria-haspopup','dialog');
      for (const key of ['left','top','width','height']) hotspot.style[key] = `${item.hotspot[key]}%`;
      if (item.hotspot.clip) Object.assign(hotspot.style, { borderRadius: '0', clipPath: `polygon(${item.hotspot.clip.map(([x, y]) => `${x}% ${y}%`).join(', ')})` });
      if (Number.isFinite(item.layer?.zIndex)) hotspot.style.zIndex = item.layer.zIndex;
      hotspots.append(hotspot);
      const indicator = document.createElement('span');
      indicator.className = 'hotspot-indicator';
      indicator.setAttribute('aria-hidden', 'true');
      for (const key of ['left','top','width','height']) indicator.style[key] = hotspot.style[key];
      hotspots.append(indicator);
    }
    const li = document.createElement('li'); const b = document.createElement('button'); fillListButton(b, item); b.addEventListener('click', () => openItem(item, b)); li.append(b); list.append(li);
    if (layer && hotspot) entries.push({item,layer,hotspot});
  }
  if (room) setupMotion(entries, room);
  requestAnimationFrame(() => fitListNames(view));
}
function cleanDisplayName(raw) {
  if (!raw.includes('|')) return raw;
  return raw.replace(/^\s*\([^)]*\)\s*\|\s*/, '').split('|')
    .map(part => part.trim()
      .replace(/([A-Z])(?=[A-Z][a-z])/g, '$1 ')
      .replace(/([a-z0-9])(?=[A-Z])/g, (char, _, index, text) =>
        /\d{4}$/.test(text.slice(0, index + 1)) && /^F\b/.test(text.slice(index + 1)) ? char : char + ' '))
    .filter(Boolean).join(' · ');
}

function setupFeaturedStrip(track) {
  const prev = $('featured-prev');
  const next = $('featured-next');
  const update = () => {
    prev.disabled = track.scrollLeft <= 1;
    next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 1;
  };
  const move = direction => track.scrollBy({
    left: direction * track.clientWidth * 0.9,
    behavior: reduceMotion.matches ? 'instant' : 'smooth'
  });
  prev.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  track.addEventListener('scroll', update);
  new ResizeObserver(update).observe(track);
  track.closest('.featured-strip').hidden = false;
  update();
}

function appendGalleryEntry(grid, href, label, images, sizes, item) {
  const entry = document.createElement('li');
  const link = document.createElement('a');
  link.href = href;
  if (images.length) {
    const source = images.find(image => image.width === 400) || images[0];
    const image = document.createElement('img');
    image.alt = '';
    image.loading = 'lazy';
    image.width = source.width;
    image.height = source.height;
    image.sizes = sizes;
    image.srcset = srcset(images);
    image.src = withV(source.src);
    link.append(image);
  }
  const homeStrip = grid.id === 'featured-track';
  if (homeStrip) {
    link.setAttribute('aria-label', label);
  } else {
    const caption = document.createElement('span');
    if (item?.names && grid.classList.contains('atlas-grid')) {
      bindLabel(caption, () => {
        caption.lang = root.lang;
        return itemName(item);
      });
    } else {
      caption.textContent = item?.names ? itemName(item) : label;
      caption.lang = item?.names ? root.lang : contentLanguage(label);
    }
    link.append(caption);
  }
  entry.append(link);
  grid.append(entry);
  if (item) {
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const state = grid.classList.contains('atlas-grid') ? { atlasCard: true } : { featuredCard: true };
      if (homeStrip) state.homeStrip = true;
      if (grid.id === 'search-grid') state.searchCard = location.hash;
      history.pushState(state, '', href);
      openItem(item, link);
    });
  }
  return link;
}
document.querySelectorAll('.site-search').forEach(form => {
  form.addEventListener('submit', event => {
    event.preventDefault();
    const q = form.elements.q.value.trim();
    if (q) location.hash = '#/search?q=' + encodeURIComponent(q);
  });
});

function renderSearch(q) {
  const grid = $('search-grid');
  const empty = $('search-empty');
  grid.replaceChildren();
  empty.replaceChildren();
  grid.hidden = empty.hidden = true;
  $('search-status').textContent = '';
  if (!q) return;

  const needle = q.toLowerCase();
  const exactCategory = catalog.categories.find(c =>
    Object.values(c.labels || {}).some(label => label.toLowerCase() === needle));
  for (const item of catalog.items) {
    if (exactCategory && item.category !== exactCategory.id) continue;
    const category = catalog.categories.find(c => c.id === item.category);
    const fields = [item.id, item.display_name, item.name, ...Object.values(item.names || {}),
      ...Object.values(item.descriptions || {}), ...Object.values(category?.labels || {}),
      item.series, item.product?.item_code, item.brand === 'Unknown' ? '' : item.brand,
      category?.label, category?.label_en, traditionalCategoryLabels[category?.id], category?.id];
    if (!fields.some(field => String(field || "").toLowerCase().includes(needle))) continue;
    const images = item.detail_images?.length ? item.detail_images : (item.card_images || []);
    const label = cleanDisplayName(item.display_name || item.name || item.id);
    appendGalleryEntry(grid, '#/item/' + item.id, label, images, '(max-width: 650px) 46vw, 31vw', item);
  }
  if (grid.childElementCount) {
    grid.hidden = false;
    $('search-status').textContent = t('searchResultCount', q, t('objectCount', grid.childElementCount));
    return;
  }
  empty.hidden = false;
  empty.append(t('empty'));
  const links = document.createElement('div');
  for (const category of catalog.categories.filter(c => c.id !== 'main-room').slice(0, 6)) {
    const link = document.createElement('a');
    link.href = '#/' + category.id;
    link.lang = categoryLanguage();
    link.textContent = localizedCategoryLabel(category);
    links.append(link);
  }
  empty.append(links);
}

let keyboardRoomLink = null;
document.addEventListener('click', (event) => {
  const link = event.target.closest('a');
  keyboardRoomLink = event.detail === 0 && link?.matches('#hub-view .room-tile, #zone-view .zone-back, .room-switcher a, .home-room-link, .home-wardrobe, .wordmark, .browse-nav a, .browse-view a') ? link : null;
});
const atlasOrder = ['tshirts', 'shirts', 'sweaters', 'hoodies', 'jackets', 'bottoms',
  'dresses', 'shoes', 'hats', 'bags', 'totes', 'accessories', 'objects', 'toys', 'magnets',
  'records', 'posters', 'rugs', 'main-room'];
let atlasReady;

function filterAtlas(id) {
  for (const button of $('atlas-filters').children) {
    button.setAttribute('aria-pressed', String(button.dataset.filter === id));
  }
  for (const section of $('atlas-sections').children) {
    section.hidden = !!id && section.dataset.category !== id;
  }
}

async function renderAtlas() {
  let colors;
  try {
    const response = await fetch(withV('data/color-sort.json'));
    if (response.ok) colors = await response.json();
  } catch {
    // Offline or missing palette: retain catalog order.
  }
  const filters = $('atlas-filters');
  const all = makeButton('', () => filterAtlas(''));
  all.dataset.filter = '';
  bindLabel(all, () => t('atlasAll'));
  filters.append(all);
  const rank = id => colors?.[id]?.key ?? Infinity;
  for (const id of atlasOrder) {
    const category = catalog.categories.find(c => c.id === id);
    const button = makeButton('', () => filterAtlas(id));
    button.dataset.filter = id;
    bindCategoryLabel(button, category);
    filters.append(button);

    const items = catalog.items.filter(item => item.category === id);
    items.sort((a, b) => rank(a.id) - rank(b.id));
    const section = document.createElement('section');
    section.dataset.category = id;
    const heading = document.createElement('h2');
    const label = document.createElement('span');
    bindCategoryLabel(label, category);
    const count = document.createElement('small');
    count.textContent = items.length;
    heading.append(label, count);
    const grid = document.createElement('ul');
    grid.className = 'atlas-grid';
    for (const item of items) {
      const images = item.card_images.length ? item.card_images : item.image ? [{src: item.image}] : [];
      const link = appendGalleryEntry(grid, '#/item/' + item.id,
        cleanDisplayName(item.display_name || item.name), images, '200px', item);
      link.dataset.itemId = item.id;
      if (colors?.[item.id]?.padding) link.dataset.padding = colors[item.id].padding;
      if (!images.length) {
        bindLabel(link.firstChild, () => item.number + ' · ' + t('photoPending'));
      }
    }
    section.append(heading, grid);
    $('atlas-sections').append(section);
  }
  filterAtlas('');
}

function route(event) {
  queueMicrotask(updateBackToTop);
  // A card opened right after our own back-navigation already owns this URL: nothing to route.
  if (dialog.open && currentItem && location.hash === `#/item/${currentItem.id}`) return;
  const returningToAtlas = dialog.open && !$('atlas-view').hidden && location.hash === '#/atlas';
  const atlasCard = history.state?.atlasCard && location.hash.startsWith('#/item/');
  const isAtlas = location.hash === '#/atlas' || atlasCard;
  $('atlas-view').hidden = !isAtlas;
  for (const link of document.querySelectorAll('.browse-nav a')) {
    if (link.hash === (isAtlas ? '#/atlas' : location.hash)) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  const returningToSearch = dialog.open && opener?.closest('#search-grid') && location.hash === $('search-view').dataset.hash;
  const returningToStrip = dialog.open && opener?.closest('#featured-track') && !location.hash.replace(/^#\/?/, '');
  const returningToFeatured = dialog.open && location.hash === '#/featured' && !$('featured-view').hidden;
  // Any real navigation (Back/Forward, zone tabs, links) closes an open or closing card immediately.
  if (dialog.open || flipState !== 'idle') { routing = true; if (dialog.open) dialog.close(); settleClose(returningToAtlas || returningToSearch || returningToFeatured || !!returningToStrip); }
  if (ghost || veil) stopFlip();  // a card still flying home does not follow us to another page
  const outfitView = $('outfit-view');
  const fromOutfit = !outfitView.hidden;
  const isOutfit = /^#\/outfit\/?$/.test(location.hash);
  outfitView.hidden = !isOutfit;
  if (!isOutfit && outfitDialog.open) outfitDialog.close();
  if (isOutfit) {
    $('hub-view').hidden = $('zone-view').hidden = $('featured-view').hidden =
      $('overview-view').hidden = $('search-view').hidden = true;
    setHomeDark(false);
    renderOutfit();
    window.scrollTo(0, 0);
    if (keyboardRoomLink) $('outfit-title').focus({ preventScroll: true });
    keyboardRoomLink = null;
    return;
  }
  if (!catalog) {
    $('hub-view').hidden = false;
    return;
  }
  const rawHash = location.hash.replace(/^#\/?/, '');
  const redirectTo = catalog.redirects?.[rawHash] || catalog.redirects?.[rawHash.replace(/\/+$/, '')];
  if (redirectTo && redirectTo !== location.hash) {
    history.replaceState(history.state, '', redirectTo.startsWith('#') ? redirectTo : `#/${redirectTo}`);
  }
  const parts = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean);
  let item = parts[0] === 'item' ? catalog.items.find(i => i.id === parts[1]) : null;
  if (isAtlas) {
    $('hub-view').hidden = $('zone-view').hidden = $('featured-view').hidden =
      $('overview-view').hidden = $('search-view').hidden = true;
    setHomeDark(false);
    if (!returningToAtlas && !item) window.scrollTo(0, 0);
    if (keyboardRoomLink) $('atlas-title').focus({ preventScroll: true });
    keyboardRoomLink = null;
    atlasReady ||= renderAtlas();
    if (item) atlasReady.then(() => {
      if (location.hash !== '#/item/' + item.id) return;
      const link = $('atlas-sections').querySelector(`[data-item-id="${item.id}"]`);
      if (link.closest('section').hidden) filterAtlas('');
      openItem(item, link);
    });
    return;
  }
  const searchHash = parts[0]?.startsWith('search') ? location.hash : item && history.state?.searchCard;
  $('search-view').hidden = !searchHash;
  if (searchHash) {
    keyboardRoomLink = null;
    $('hub-view').hidden = $('zone-view').hidden = $('featured-view').hidden = $('overview-view').hidden = true;
    setHomeDark(false);
    const q = new URLSearchParams(searchHash.slice(searchHash.indexOf('?') + 1)).get('q') || '';
    $('search-query').value = q;
    if (returningToSearch) return;
    if (!item || $('search-view').dataset.hash !== searchHash) {
      $('search-view').dataset.hash = searchHash;
      renderSearch(q);
    }
    if (item) openItem(item, $('search-grid').querySelector(`[href="#/item/${item.id}"]`));
    else window.scrollTo(0, 0);
    return;
  }
  // Back/Forward onto an entry whose card was opened in-page (tagged state) returns to the zone only:
  // the card is not reopened and the entry is rewritten to the zone URL. Typed/shared #/item links
  // and a reload still open the card (no tag, or not a navigation event).
  const featuredCard = item && history.state?.featuredCard &&
    $(history.state.homeStrip ? 'featured-track' : 'featured-grid').querySelector(`[href="#/item/${item.id}"]`);
  if (featuredCard && history.state.homeStrip) {
    $('hub-view').hidden = false;
    $('zone-view').hidden = $('featured-view').hidden = $('overview-view').hidden = true;
    openItem(item, featuredCard);
    return;
  }
  const gallery = featuredCard || parts[0] === 'featured' ? 'featured' : parts[0] === 'overview' ? 'overview' : null;
  const zone = gallery ? null : item ? catalog.zones.find(z => z.id === item.zone) : catalog.zones.find(z => z.category === parts[0] && (!parts[1] || z.letter === parts[1] || z.id === parts[1]));
  if (item && zone && event && history.state?.collectionCard) {
    history.replaceState(null, '', zoneHash(zone));
    item = null;
  }
  const fromHub = !$('hub-view').hidden;
  const keyboardLink = keyboardRoomLink;
  keyboardRoomLink = null;
  const previousCategory = $('zone-view').dataset.category;
  $('hub-view').hidden = !!(zone || gallery);
  if ($('hub-view').hidden) setHomeDark(false);
  $('zone-view').hidden = !zone;
  $('featured-view').hidden = gallery !== 'featured';
  $('overview-view').hidden = gallery !== 'overview';
  if (gallery) {
    if (!returningToFeatured && !featuredCard) window.scrollTo(0, 0);
    if (keyboardLink) $(`${gallery}-title`).focus({ preventScroll: true });
    if (featuredCard) openItem(item, featuredCard);
    return;
  }
  if (zone) {
    if (activeZone !== zone.id) { renderZone(zone); window.scrollTo(0, 0); }
    if (fromHub) window.scrollTo(0, 0);
    if (keyboardLink) $('zone-view').querySelector('h1').focus({ preventScroll: true });
    if (item) {
      if (zone.layout === 'record-wall') requestAnimationFrame(() => openShelfItem(item));
      else requestAnimationFrame(() => openItem(item, $('zone-view').querySelector(`button[data-item-id="${item.id}"]`)));
    }
  } else {
    if (!returningToStrip) window.scrollTo(0, 0);
    if (keyboardLink && fromOutfit) $('hub-view').querySelector('.home-wardrobe').focus({ preventScroll: true });
    else if (!fromHub && keyboardLink) $('hub-view').querySelector(`[href="#/${previousCategory}"]`)?.focus();
  }
}
const OVERVIEW_GROUPS = [
  { label: 'clothing', ids: ['jackets','shirts','tshirts','bottoms','dresses','sweaters','hoodies','hats','shoes'] },
  { label: 'bags', ids: ['bags','totes','accessories'] },
  { label: 'objects', ids: ['main-room','objects','toys','magnets','posters','records','rugs'] },
];

function overviewPhotoPath(photo) {
  const src = typeof photo === 'string' ? photo : photo?.src;
  return typeof src === 'string' ? src.trim() : '';
}

function overviewRoomPhoto(category) {
  for (const item of catalog.items) {
    if (item.category !== category.id) continue;
    const cards = (item.card_images || []).filter(overviewPhotoPath);
    // A 400 variant can be cropped to less than 400px on both sides.
    const smallCard = cards.find(card => /-400\.[^./?]+(?:\?|$)/.test(overviewPhotoPath(card))
      || Math.max(card.width, card.height) === 400);
    const src = overviewPhotoPath(smallCard || cards[0]) || overviewPhotoPath(item.image);
    if (src) return src;
    if (category.id === 'records') {
      const recordPhoto = [item.cover_image, item.disc_images, item.back_images]
        .flat().map(overviewPhotoPath).find(Boolean);
      if (recordPhoto) return recordPhoto;
    }
  }
  const zone = catalog.zones.find(z => z.id === category.cover_zone);
  return overviewPhotoPath(zone?.cover || zone?.images?.at(-1));
}

function overviewRoomPlaceholder() {
  const placeholder = document.createElement('span');
  placeholder.className = 'overview-room-thumb overview-room-placeholder';
  placeholder.setAttribute('aria-hidden', 'true');
  return placeholder;
}

function overviewRoomThumbnail(category) {
  const src = overviewRoomPhoto(category);
  if (!src) return overviewRoomPlaceholder();
  const img = document.createElement('img');
  img.className = 'overview-room-thumb';
  img.loading = 'lazy';
  img.alt = '';
  img.decoding = 'async';
  img.addEventListener('error', () => img.replaceWith(overviewRoomPlaceholder()), { once: true });
  img.src = withV(src);
  return img;
}

async function fetchSiteJSON(path) {
  const response = await fetch(withV(path));
  if (!response.ok) throw new Error(`Unable to load ${path}`);
  return response.json();
}
let catalogPromise;
function loadCatalog() {
  return catalogPromise ??= fetchSiteJSON('data/catalog.json');
}

async function initCatalog() {
  try {
    catalog = await loadCatalog();
    for (const c of catalog.categories) {
      const z = catalog.zones.find(z => z.id === c.cover_zone); const a = document.createElement('a'); a.className = 'room-tile'; a.href = `#/${c.id}`;
      const cover = z?.cover || z?.images?.at(-1);
      if (cover) {
        const img = document.createElement('img'); img.loading = 'lazy'; img.src = withV(cover.src); img.srcset = `${withV(cover.src)} ${cover.width}w`; img.sizes = '(max-width: 650px) 45vw, 300px'; img.width = cover.width; img.height = cover.height; img.alt = '';
        a.append(img);
      } else if (z?.layout === 'record-wall') {
        const preview = document.createElement('span');
        preview.className = 'records-preview';
        preview.setAttribute('aria-hidden', 'true');
        a.append(preview);
      } else {
        a.classList.add('room-tile-text');
      }
      const count = document.createElement('small');
      const label = document.createElement('span');
      label.className = 'room-tile-name';
      bindCategoryLabel(label, c);
      const rooms = catalog.zones.filter(z => z.category === c.id).length;
      bindLabel(count, () => `${t('objectCount', c.count)} · ${t('roomCount', rooms)}`);
      a.append(label, count);
      $('room-tiles').append(a);
    }
    if (!reduceMotion.matches && window.IntersectionObserver) {
      const observer = new IntersectionObserver(entries => {
        let index = 0;
        for (const entry of entries) {
          if (!entry.isIntersecting || entry.intersectionRatio < 0.12) continue;
          entry.target.style.setProperty('--reveal-delay', `${index++ * 60}ms`);
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      }, { threshold: 0.12 });
      for (const tile of document.querySelectorAll('#room-tiles .room-tile')) {
        tile.classList.add('tile-reveal');
        observer.observe(tile);
      }
    }
    for (const group of OVERVIEW_GROUPS) {
      const rooms = catalog.categories.filter(c => group.ids.includes(c.id));
      const section = document.createElement('section');
      section.className = 'overview-group';
      const heading = document.createElement('h2');
      const total = document.createElement('small');
      bindLabel(total, () => t('objectCount', rooms.reduce((sum, c) => sum + c.count, 0)));
      const name = document.createTextNode('');
      bindLabel(name, () => t(group.label) + ' ');
      heading.append(name, total);
      const list = document.createElement('ul');
      list.className = 'overview-room-list';
      for (const c of rooms) {
        const row = document.createElement('li');
        const link = document.createElement('a');
        link.href = '#/' + c.id;
        const label = document.createElement('span');
        label.className = 'overview-room-label';
        bindCategoryLabel(label, c);
        const count = document.createElement('small');
        bindLabel(count, () => t('objectCount', c.count));
        link.append(overviewRoomThumbnail(c), label, count);
        row.append(link);
        list.append(row);
      }
      section.append(heading, list);
      $('overview-groups').append(section);
    }
    try {
      const featuredResponse = await fetch(withV('data/featured.json'));
      if (!featuredResponse.ok) throw new Error('Featured photos unavailable');
      const ids = await featuredResponse.json();
      for (const id of ids) {
        const item = catalog.items.find(entry => entry.id === id);
        if (!item?.detail_images?.length) continue;
        const label = cleanDisplayName(item.display_name || item.name || id);
        appendGalleryEntry($('featured-track'), `#/item/${id}`, label,
          item.detail_images, '(max-width: 650px) 60vw, 220px', item);
        appendGalleryEntry($('featured-grid'), `#/item/${id}`, label,
          item.detail_images, '(max-width: 650px) 46vw, 31vw', item);
      }
      if ($('featured-track').childElementCount) setupFeaturedStrip($('featured-track'));
    } catch (error) {
      console.error(error);
    }
    route();
  } catch (error) { bindLabel($('data-status'), () => t('error')); console.error(error); }
}
const backToTop = $('back-to-top');
function updateBackToTop() {
  backToTop.hidden = ($('hub-view').hidden && $('featured-view').hidden && $('atlas-view').hidden) ||
    window.scrollY <= window.innerHeight || document.body.classList.contains('modal-open');
}
window.addEventListener('scroll', updateBackToTop, { passive: true });
window.addEventListener('resize', updateBackToTop);
backToTop.addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
  $(!$('atlas-view').hidden ? 'atlas-title' : $('hub-view').hidden ? 'featured-title' : 'page-title').focus({ preventScroll: true });
});
window.addEventListener('hashchange', route);
if (/^#\/outfit\/?$/.test(location.hash)) route();
initCatalog();
