// Builds the full question bank: hand-written questions + questions generated from reliable datasets.
import fs from 'fs';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const countries = require('world-countries');
const NAMES = require('./names.js');
const EL = require('./elements.js');
const PT = require('periodic-table');
const CUR = require('cldr-numbers-full/main/ar/currencies.json').main.ar.numbers.currencies;
const { quran } = await import('quran-meta/hafs');
const GEO = JSON.parse(fs.readFileSync('geo.json', 'utf8'));            // second source: GeoNames
const CL = require('countries-list').countries;                        // third source: countries-list
const norm = x => (x || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z]/g, '').replace(/^(city of|saint|st)/, '');
const REJ = []; const rej = (k, why) => REJ.push(k + ': ' + why);

// deterministic RNG so the bank is reproducible
let seed = 20261220;
const rnd = () => { seed = (seed * 1664525 + 1013904223) % 4294967296; return seed / 4294967296; };
const pick = a => a[Math.floor(rnd() * a.length)];
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const LRM = '\u200E';
const join = a => a.join('، ');

const cats = {}; // name -> {ic, q: Map(question -> [p,q,a])}
function add(cat, ic, p, q, a) {
  cats[cat] ??= { ic, q: new Map() };
  if (!cats[cat].q.has(q)) cats[cat].q.set(q, [p, q, String(a)]);
}

// ---------- hand-written bank ----------
for (const c of JSON.parse(fs.readFileSync('hand.json', 'utf8'))) for (const [p, q, a] of c.q) add(c.n, c.ic, p, q, a);

// ---------- countries ----------
const set = countries.filter(c => NAMES[c.cca3]);
const by = Object.fromEntries(set.map(c => [c.cca3, c]));
const nm = c => NAMES[c.cca3][0];
const FAMOUS = new Set('SAU ARE KWT QAT BHR OMN YEM IRQ JOR SYR LBN PSE EGY SDN LBY TUN DZA MAR MRT SOM DJI COM USA CAN MEX BRA ARG GBR FRA DEU ITA ESP PRT RUS CHN JPN IND PAK TUR IRN IDN MYS AUS NZL ZAF NGA KOR GRC NLD BEL CHE SWE NOR AFG BGD ETH KEN'.split(' '));
const MID = new Set('AUT DNK FIN POL UKR IRL CZE HUN ROU BGR SRB HRV CHL COL PER VEN CUB URY ECU BOL PRY THA VNM PHL SGP LKA NPL KAZ UZB AZE GEO ARM SEN MLI NER TCD CMR GHA CIV TZA UGA AGO COD MOZ ZWE ZMB MDG BHS JAM ISL LUX MCO VAT MDV BRN KHM MMR MNG PRK TKM KGZ TJK ERI SSD'.split(' '));
const lvl = c => FAMOUS.has(c.cca3) ? 200 : MID.has(c.cca3) ? 400 : 600;
const lvl2 = (a, b) => Math.max(lvl(a), lvl(b));

// capitals -> hand category "عواصم ودول"
const CAPC = 'عواصم ودول';
const handCap = [...(cats[CAPC]?.q.keys() || [])].join(' ');
for (const c of set) {
  const cap = NAMES[c.cca3][1]; if (!cap || handCap.includes(nm(c).replace(/^(ال)/, ''))) continue;
  const en = norm(c.capital[0]), g = norm(GEO[c.cca3]?.capital), l = norm(CL[c.cca2]?.capital);
  if (en !== g && en !== l) { rej(c.cca3, `capital ${c.capital[0]} / ${GEO[c.cca3]?.capital} / ${CL[c.cca2]?.capital}`); continue; }
  add(CAPC, 'flag', lvl(c), `ما عاصمة ${nm(c)}؟`, cap);
  if (cap !== nm(c) && !cap.includes(nm(c)) && !nm(c).includes(cap)) add(CAPC, 'flag', lvl(c), `مدينة ${cap} عاصمة أي دولة؟`, nm(c));
}

// continents
const W = 'دول العالم', WI = 'globe2';
const CONT = c => {
  if (['RUS', 'TUR', 'KAZ', 'AZE', 'GEO', 'ARM', 'CYP'].includes(c.cca3)) return null; // transcontinental
  if (c.region === 'Africa') return 'أفريقيا';
  if (c.region === 'Asia') return 'آسيا';
  if (c.region === 'Europe') return 'أوروبا';
  if (c.region === 'Oceania') return 'أوقيانوسيا (أستراليا والمحيط الهادئ)';
  if (c.region === 'Americas') return c.subregion === 'South America' ? 'أمريكا الجنوبية' : 'أمريكا الشمالية';
  return null;
};
const GC = { AF: 'أفريقيا', AS: 'آسيا', EU: 'أوروبا', OC: 'أوقيانوسيا (أستراليا والمحيط الهادئ)', NA: 'أمريكا الشمالية', SA: 'أمريكا الجنوبية' };
const CONT0 = CONT;
const CONTV = c => { const k = CONT0(c); if (!k) return null; if (GC[GEO[c.cca3]?.cont] !== k) { rej(c.cca3, 'continent ' + k + ' / ' + GEO[c.cca3]?.cont); return null; } return k; };
for (const c of set) { const k = CONTV(c); if (k) add(W, WI, lvl(c), `ما القارة التي تضم ${nm(c)}؟`, k); }
// odd-one-out by continent
const contList = [...new Set(set.map(CONTV).filter(Boolean))];
for (let i = 0; i < 6000; i++) {
  const k = pick(contList);
  const inK = set.filter(c => CONTV(c) === k), out = set.filter(c => CONTV(c) && CONTV(c) !== k);
  const a = pick(inK), o = shuffle(out.slice()).slice(0, 2);
  const opts = shuffle([a, ...o]);
  const shortK = k.split(' (')[0];
  add(W, WI, Math.max(lvl(a), ...o.map(lvl)), `أيّ هذه الدول تقع في ${shortK}: ${join(opts.map(nm))}؟`, nm(a));
}
// currencies
const CFIX = { 'فرنك بروندي': 'فرنك بوروندي', 'دولار بربادوسي': 'دولار باربادوسي', 'بولا بتسواني': 'بولا بوتسواني', 'اسكودو الرأس الأخضر': 'إسكودو الرأس الأخضر', 'بيزو الدومنيكان': 'بيزو دومينيكاني', 'ناكفا أريتري': 'ناكفا إريتري', 'بير أثيوبي': 'بير إثيوبي', 'لارى جورجي': 'لاري جورجي', 'سيدي غانا': 'سيدي غاني', 'ليمبيرا هنداروس': 'ليمبيرا هندوراسي', 'جوردى هايتي': 'غورد هايتي', 'روبية هندي': 'روبية هندية', 'روبية نيبالي': 'روبية نيبالية', 'روبية باكستاني': 'روبية باكستانية', 'سوم قيرغستاني': 'سوم قيرغيزستاني', 'روفيه جزر المالديف': 'روفية مالديفية', 'بيزو اوروغواي': 'بيزو أوروغوياني', 'هريفنيا أوكراني': 'هريفنيا أوكرانية', 'دولار ترينداد وتوباغو': 'دولار ترينيداد وتوباغو', 'باخت تايلاندي': 'بات تايلاندي', 'دونج فيتنامي': 'دونغ فيتنامي', 'ليون سيراليوني - 1964-2022': 'ليون سيراليوني', 'شلن كينيي': 'شلن كيني', 'قرطبة نيكاراغوا': 'كوردوبا نيكاراغوي', 'كوتزال غواتيمالا': 'كتزال غواتيمالي', 'مانات أذربيجان': 'مانات أذربيجاني', 'مانات تركمانستان': 'مانات تركمانستاني', 'تينغ كازاخستاني': 'تينغ كازاخستاني', 'فرنك غينيا': 'فرنك غيني', 'دولار غيانا': 'دولار غياني', 'كيات ميانمار': 'كيات ميانماري', 'قرطبة': 'كوردوبا' };
const curName = k => CFIX[CUR[k].displayName] || CUR[k].displayName;
const CUR_OVERRIDE = { BGR: 'EUR' }; // Bulgaria adopted the euro on 1 Jan 2026
const curOf = c => { if (CUR_OVERRIDE[c.cca3]) return CUR_OVERRIDE[c.cca3]; { const k0 = Object.keys(c.currencies || {}); if (k0.length !== 1 || (GEO[c.cca3]?.cur !== k0[0] && !(CL[c.cca2]?.currency || []).includes(k0[0]))) { rej(c.cca3, 'currency ' + k0 + ' / ' + GEO[c.cca3]?.cur); return null; } } const k = Object.keys(c.currencies || {}); return k.length === 1 && CUR[k[0]] ? k[0] : null; };
const curCount = {}; set.forEach(c => { const k = curOf(c); if (k) curCount[k] = (curCount[k] || 0) + 1; });
for (const c of set) {
  const k = curOf(c); if (!k) continue;
  const name = curName(k);
  add(W, WI, lvl(c), `ما العملة الرسمية في ${nm(c)}؟`, name);
  if (curCount[k] === 1) add(W, WI, lvl(c), `«${name}» هي العملة الرسمية لأي دولة؟`, nm(c));
}
// calling codes
const codeOf = c => { if (!(c.idd?.root && c.idd.suffixes?.length === 1)) return null; const k = c.idd.root + c.idd.suffixes[0], d = k.replace(/\D/g, ''); if (GEO[c.cca3]?.phone.replace(/\D/g, '') !== d && !(CL[c.cca2]?.phone || []).map(String).includes(d)) { rej(c.cca3, 'phone ' + k); return null; } return k; };
const codeCount = {}; set.forEach(c => { const k = codeOf(c); if (k) codeCount[k] = (codeCount[k] || 0) + 1; });
for (const c of set) {
  const k = codeOf(c); if (!k) continue;
  add(W, WI, lvl(c) === 200 ? 400 : 600, `ما مفتاح الاتصال الدولي لدولة ${nm(c)}؟`, LRM + k);
  if (codeCount[k] === 1) add(W, WI, 600, `مفتاح الاتصال الدولي ${LRM}${k} لأي دولة؟`, nm(c));
}
// internet domains
for (const c of set) {
  const t = (c.tld || [])[0]; if (!t || !/^\.[a-z]{2}$/.test(t)) continue; if (GEO[c.cca3]?.tld !== t) { rej(c.cca3, 'tld ' + t); continue; }
  add(W, WI, lvl(c) === 200 ? 400 : 600, `ما نطاق الإنترنت الخاص بدولة ${nm(c)}؟`, LRM + t);
  add(W, WI, lvl(c) === 200 ? 400 : 600, `نطاق الإنترنت «${t}» يخص أي دولة؟`, nm(c));
}
// landlocked
// neighbours (Israel is not in the set; any country whose border list leaves the set gets no count question)
const nbOK = c => { const a = [...(c.borders || [])].sort().join(), g = [...(GEO[c.cca3]?.nb || [])].sort().join(); if (a !== g) rej(c.cca3, 'borders ' + a + ' / ' + g); return a === g; };
for (const c of set) {
  if (!nbOK(c)) continue;
  const b = c.borders || [];
  const inSet = b.filter(x => by[x]);
  if (inSet.length === b.length) add(W, WI, lvl(c) === 200 ? 400 : 600, `كم دولة تحدّ ${nm(c)} برّاً؟`, b.length === 0 ? 'لا تحدها أي دولة برّاً' : String(b.length));
  if (inSet.length) add(W, WI, lvl(c), `اذكر دولة واحدة تحدّ ${nm(c)} برّاً.`, 'أيٌّ من: ' + join(inSet.map(x => nm(by[x]))));
}
const pairs = new Set();
const NB = c => new Set(GEO[c.cca3]?.nb || []);
for (const c of set) for (const x of c.borders || []) if (by[x] && NB(c).has(x) && NB(by[x]).has(c.cca3)) pairs.add([c.cca3, x].sort().join('-'));
for (const p of pairs) {
  const [a, b] = p.split('-').map(x => by[x]);
  add(W, WI, lvl2(a, b), `هل توجد حدود برية مشتركة بين ${nm(a)} و${nm(b)}؟`, 'نعم');
  const cand = set.filter(o => o.subregion === a.subregion && o !== a && !(a.borders || []).includes(o.cca3) && !NB(a).has(o.cca3) && !NB(o).has(a.cca3) && !(o.borders || []).includes(a.cca3));
  if (cand.length) { const o = pick(cand); add(W, WI, lvl2(a, o), `هل توجد حدود برية مشتركة بين ${nm(a)} و${nm(o)}؟`, 'لا'); }
}

// ---------- areas ----------
const A = 'مساحات الدول', AI = 'ruler';
const areaSet = set.filter(c => c.area > 0 && !['MAR', 'SDN', 'SSD', 'PSE', 'IND', 'CHN', 'PAK'].includes(c.cca3)); // skip disputed totals
const fmtA = n => Math.round(n).toLocaleString('en-US');
for (let i = 0; i < areaSet.length; i++) for (let j = i + 1; j < areaSet.length; j++) {
  let a = areaSet[i], b = areaSet[j]; if (a.area < b.area) [a, b] = [b, a];
  const r = a.area / b.area; if (r < 1.6) continue;
  const ga = GEO[a.cca3]?.area, gb = GEO[b.cca3]?.area; if (!ga || !gb || ga / gb < 1.6) continue;
  const p = r >= 6 && lvl2(a, b) === 200 ? 200 : r >= 3 && lvl2(a, b) <= 400 ? 400 : 600;
  const [x, y] = rnd() < .5 ? [a, b] : [b, a];
  add(A, AI, p, `أيهما أكبر مساحةً: ${nm(x)} أم ${nm(y)}؟`, nm(a));
}
for (let i = 0; i < 9000; i++) {
  const t = shuffle(areaSet.slice()).slice(0, 3).sort((u, v) => v.area - u.area);
  const big = rnd() < .55;
  if (big ? t[0].area / t[1].area < 1.6 : t[1].area / t[2].area < 1.6) continue;
  const G = t.map(x => GEO[x.cca3]?.area || 0); if (big ? !(G[0] / G[1] >= 1.6 && G[0] / G[2] >= 1.6) : !(G[2] && G[0] / G[2] >= 1.6 && G[1] / G[2] >= 1.6)) continue;
  const ans = big ? t[0] : t[2];
  const opts = shuffle(t.slice());
  add(A, AI, Math.max(...t.map(lvl)), `أيّ هذه الدول ${big ? 'أكبر' : 'أصغر'} مساحةً: ${join(opts.map(nm))}؟`, nm(ans));
}

// ---------- elements ----------
const E = 'العناصر الكيميائية', EIc = 'flask';
const SYM = Object.fromEntries(PT.all().map(e => [e.atomicNumber, e.symbol]));
Object.assign(SYM, { 113: 'Nh', 114: 'Fl', 115: 'Mc', 116: 'Lv', 117: 'Ts', 118: 'Og' });
const FAM_EL = new Set([1, 2, 6, 7, 8, 11, 13, 17, 19, 20, 26, 29, 47, 50, 79, 80, 82, 92]);
const elP = n => FAM_EL.has(n) ? 200 : n <= 30 ? 400 : 600;
const STATE = { solid: 'صلبة', liquid: 'سائلة', gas: 'غازية' };
const BLOCK = { 'noble gas': 'الغازات النبيلة', 'alkali metal': 'الفلزات القلوية', 'alkaline earth metal': 'الفلزات القلوية الترابية', halogen: 'الهالوجينات', metalloid: 'أشباه الفلزات', 'transition metal': 'الفلزات الانتقالية', lanthanoid: 'اللانثانيدات', actinoid: 'الأكتينيدات' };
for (let n = 1; n <= 118; n++) {
  const name = EL[n], s = SYM[n];
  add(E, EIc, elP(n), `ما الرمز الكيميائي لعنصر ${name}؟`, LRM + s);
  add(E, EIc, elP(n), `ما العنصر الكيميائي الذي رمزه ${s}؟`, name);
  add(E, EIc, n <= 20 ? 400 : 600, `ما العدد الذري لعنصر ${name}؟`, String(n));
  add(E, EIc, n <= 10 ? 400 : 600, `ما العنصر الذي عدده الذري ${n}؟`, name);
}
for (const e of PT.all()) {
  const n = e.atomicNumber; if (n > 100) continue;
  if (STATE[e.standardState]) add(E, EIc, FAM_EL.has(n) ? 400 : 600, `ما حالة عنصر ${EL[n]} في درجة حرارة الغرفة؟`, STATE[e.standardState]);
  if (BLOCK[e.groupBlock]) add(E, EIc, FAM_EL.has(n) ? 400 : 600, `إلى أي عائلة في الجدول الدوري ينتمي عنصر ${EL[n]}؟`, BLOCK[e.groupBlock]);
}
for (let i = 0; i < 2500; i++) {
  const a = 1 + Math.floor(rnd() * 92), b = 1 + Math.floor(rnd() * 92); if (Math.abs(a - b) < 3) continue;
  add(E, EIc, Math.max(elP(a), elP(b)), `أيهما أكبر عدداً ذرياً: ${EL[a]} أم ${EL[b]}؟`, `${EL[Math.max(a, b)]} (${Math.max(a, b)})`);
}

// ---------- Quran ----------
const Q = 'سور القرآن', QI = 'book';
const SFIX = { 'سبإ': 'سبأ', 'النبإ': 'النبأ' };
const strip = s => { const t = s.normalize('NFC').replace(/[\u064B-\u0653\u0670\u06E1]/g, ''); return SFIX[t] || t; };
const S = n => strip(quran.getSurahMeta(n).name);
const ayahCounts = {}; for (let n = 1; n <= 114; n++) { const k = quran.getSurahMeta(n).ayahCount; ayahCounts[k] = (ayahCounts[k] || 0) + 1; }
const FAM_S = new Set([1, 2, 3, 4, 18, 36, 55, 56, 67, 112, 113, 114, 19, 12, 103, 108, 110, 97, 1]);
const DISPUTED = new Set([13, 22, 55, 76, 98, 99]);
for (let n = 1; n <= 114; n++) {
  const m = quran.getSurahMeta(n), name = S(n), juz = quran.findJuz(n, 1), page = quran.findPage(n, 1);
  const easy = n <= 4 || n >= 105 || FAM_S.has(n);
  add(Q, QI, easy ? 400 : 600, `كم عدد آيات سورة ${name}؟`, `${m.ayahCount}`);
  if (ayahCounts[m.ayahCount] === 1) add(Q, QI, 600, `ما السورة التي عدد آياتها ${m.ayahCount}؟`, `سورة ${name}`);
  add(Q, QI, easy ? 200 : n <= 20 || n >= 90 ? 400 : 600, `ما ترتيب سورة ${name} في المصحف؟`, `${n}`);
  add(Q, QI, n <= 4 || n >= 108 ? 200 : n <= 20 || n >= 90 ? 400 : 600, `ما السورة رقم ${n} في ترتيب المصحف؟`, `سورة ${name}`);
  if (!DISPUTED.has(n)) add(Q, QI, easy ? 400 : 600, `هل سورة ${name} مكية أم مدنية؟`, m.isMeccan ? 'مكية' : 'مدنية');
  add(Q, QI, juz === 30 ? 400 : 600, `في أي جزء من القرآن تبدأ سورة ${name}؟`, `الجزء ${juz}`);
  add(Q, QI, 600, `في أي صفحة تبدأ سورة ${name} في مصحف المدينة النبوية؟`, `الصفحة ${page}`);
  if (n < 114) add(Q, QI, n >= 77 ? 200 : 400, `ما السورة التي تأتي بعد سورة ${name} في المصحف؟`, `سورة ${S(n + 1)}`);
  if (n > 1) add(Q, QI, n >= 78 ? 200 : 400, `ما السورة التي تأتي قبل سورة ${name} في المصحف؟`, `سورة ${S(n - 1)}`);
}

// ---------- mental maths ----------
const M = 'حساب ذهني', MI = 'calc2';
for (let a = 2; a <= 12; a++) for (let b = a; b <= 12; b++) add(M, MI, 200, `ما حاصل ضرب ${a} × ${b}؟`, a * b);
for (let a = 13; a <= 99; a++) for (let b = 2; b <= 9; b++) add(M, MI, a < 20 || b <= 3 ? 400 : 600, `ما حاصل ضرب ${a} × ${b}؟`, a * b);
for (let a = 11; a <= 99; a++) add(M, MI, a <= 25 ? 400 : 600, `ما مربع العدد ${a}؟`, a * a);
for (let a = 2; a <= 30; a++) add(M, MI, a <= 12 ? 200 : 400, `ما الجذر التربيعي للعدد ${a * a}؟`, a);
for (let a = 2; a <= 15; a++) add(M, MI, a <= 5 ? 400 : 600, `ما مكعب العدد ${a}؟`, a ** 3);
for (let b = 2; b <= 12; b++) for (let a = 2; a <= 60; a++) add(M, MI, a <= 12 ? 200 : 400, `ما ناتج قسمة ${a * b} ÷ ${b}؟`, a);
for (let i = 0; i < 1600; i++) { const a = 100 + Math.floor(rnd() * 900), b = 100 + Math.floor(rnd() * 900); add(M, MI, 400, `ما ناتج ${a} + ${b}؟`, a + b); }
for (let i = 0; i < 1600; i++) { let a = 100 + Math.floor(rnd() * 900), b = 100 + Math.floor(rnd() * 900); if (a < b) [a, b] = [b, a]; add(M, MI, 400, `ما ناتج ${a} − ${b}؟`, a - b); }
for (let i = 0; i < 800; i++) { const a = 10 + Math.floor(rnd() * 90), b = 10 + Math.floor(rnd() * 90); add(M, MI, 600, `ما حاصل ضرب ${a} × ${b}؟`, a * b); }
for (const p of [5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80, 90]) for (let n = 20; n <= 2000; n += 20) {
  const v = p * n / 100; if (!Number.isInteger(v)) continue;
  add(M, MI, [10, 50, 25].includes(p) && n <= 400 ? 200 : p % 10 === 0 ? 400 : 600, `كم تساوي ${p}% من ${n}؟`, v);
}

// ---------- Roman numerals ----------
const R = 'أرقام رومانية', RI = 'roman';
const roman = n => [[1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'], [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'], [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']].reduce((s, [v, r]) => { while (n >= v) { s += r; n -= v; } return s; }, '');
const rp = n => n <= 20 ? 200 : n <= 100 ? 400 : 600;
for (let n = 1; n <= 3999; n++) add(R, RI, rp(n), `ما قيمة الرقم الروماني ${roman(n)}؟`, n);
for (let n = 1; n <= 3999; n++) if (n <= 200 || rnd() < .6) add(R, RI, rp(n), `كيف يُكتب العدد ${n} بالأرقام الرومانية؟`, LRM + roman(n));

// ---------- units & time ----------
const U = 'وحدات وقياسات', UI = 'clock';
// [singular, dual (genitive), plural, accusative singular]
const UF = {
  'ساعة': ['ساعة', 'ساعتين', 'ساعات', 'ساعةً'], 'دقيقة': ['دقيقة', 'دقيقتين', 'دقائق', 'دقيقةً'], 'ثانية': ['ثانية', 'ثانيتين', 'ثوانٍ', 'ثانيةً'],
  'يوم': ['يوم', 'يومين', 'أيام', 'يوماً'], 'أسبوع': ['أسبوع', 'أسبوعين', 'أسابيع', 'أسبوعاً'], 'شهر': ['شهر', 'شهرين', 'أشهر', 'شهراً'],
  'سنة': ['سنة', 'سنتين', 'سنوات', 'سنةً'], 'عقد': ['عقد', 'عقدين', 'عقود', 'عقداً'], 'قرن': ['قرن', 'قرنين', 'قرون', 'قرناً'],
  'كيلومتر': ['كيلومتر', 'كيلومترين', 'كيلومترات', 'كيلومتراً'], 'متر': ['متر', 'مترين', 'أمتار', 'متراً'], 'سنتيمتر': ['سنتيمتر', 'سنتيمترين', 'سنتيمترات', 'سنتيمتراً'],
  'مليمتر': ['مليمتر', 'مليمترين', 'مليمترات', 'مليمتراً'], 'كيلوغرام': ['كيلوغرام', 'كيلوغرامين', 'كيلوغرامات', 'كيلوغراماً'], 'غرام': ['غرام', 'غرامين', 'غرامات', 'غراماً'],
  'طن': ['طن', 'طنين', 'أطنان', 'طناً'], 'لتر': ['لتر', 'لترين', 'لترات', 'لتراً'], 'مليلتر': ['مليلتر', 'مليلترين', 'مليلترات', 'مليلتراً'],
  'هكتار': ['هكتار', 'هكتارين', 'هكتارات', 'هكتاراً'], 'متر مربع': ['متر مربع', 'مترين مربعين', 'أمتار مربعة', 'متراً مربعاً'], 'بوصة': ['بوصة', 'بوصتين', 'بوصات', 'بوصةً'],
};
// number + counted noun after «في» (genitive context)
const counted = (n, u) => { const f = UF[u], r = n % 100; if (n === 1) return f[0] + ' واحد'; if (n === 2) return f[1]; if (r >= 3 && r <= 10) return `${n} ${f[2]}`; if (r >= 11 && r <= 99) return `${n} ${f[3]}`; return `${n} ${f[0]}`; };
const conv = [['ساعة', 'دقيقة', 60, 48], ['دقيقة', 'ثانية', 60, 60], ['يوم', 'ساعة', 24, 60], ['أسبوع', 'يوم', 7, 104], ['سنة', 'شهر', 12, 60], ['عقد', 'سنة', 10, 30], ['قرن', 'سنة', 100, 30], ['كيلومتر', 'متر', 1000, 100], ['متر', 'سنتيمتر', 100, 100], ['سنتيمتر', 'مليمتر', 10, 100], ['كيلوغرام', 'غرام', 1000, 100], ['طن', 'كيلوغرام', 1000, 60], ['لتر', 'مليلتر', 1000, 60], ['ساعة', 'ثانية', 3600, 24], ['يوم', 'دقيقة', 1440, 10], ['هكتار', 'متر مربع', 10000, 30]];
for (const [from, to, f, max] of conv) for (let n = 2; n <= max; n++) add(U, UI, f >= 1000 || n > 30 ? 400 : 200, `كم ${UF[to][3]} في ${counted(n, from)}؟`, (n * f).toLocaleString('en-US'));
for (let n = 2; n <= 60; n++) add(U, UI, 600, `كم سنتيمتراً في ${counted(n, 'بوصة')}؟`, +(n * 2.54).toFixed(2));
for (let c = -40; c <= 100; c += 5) { const f = c * 9 / 5 + 32; if (Number.isInteger(f)) add(U, UI, 600, `كم تساوي ${c} درجة مئوية بالفهرنهايت؟`, LRM + `${f}°F`); }

// ---------- letters & calendar ----------
const L = 'حروف وتقويم', LI = 'cal';
const HIJ = ['محرم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان', 'رمضان', 'شوال', 'ذو القعدة', 'ذو الحجة'];
const GRE = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
const SYR = ['كانون الثاني', 'شباط', 'آذار', 'نيسان', 'أيار', 'حزيران', 'تموز', 'آب', 'أيلول', 'تشرين الأول', 'تشرين الثاني', 'كانون الأول'];
const ORD = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر', 'الحادي عشر', 'الثاني عشر'];
const gen = m => m.replace(/^ذو /, 'ذي ');
HIJ.forEach((m, i) => { add(L, LI, [0, 8, 11].includes(i) ? 200 : 400, `ما ترتيب شهر ${gen(m)} بين الشهور الهجرية؟`, `الشهر ${ORD[i]}`); add(L, LI, 400, `ما الشهر الهجري ${ORD[i]}؟`, m); if (i < 11) add(L, LI, 400, `ما الشهر الهجري الذي يأتي بعد شهر ${gen(m)}؟`, HIJ[i + 1]); });
GRE.forEach((m, i) => { add(L, LI, 200, `ما ترتيب شهر ${m} بين الشهور الميلادية؟`, `الشهر ${ORD[i]}`); add(L, LI, 400, `ما الاسم السرياني المستخدم في بلاد الشام لشهر ${m}؟`, SYR[i]); add(L, LI, 400, `شهر ${SYR[i]} يقابل أي شهر ميلادي؟`, m); });
const HJ = 'أ ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي'.split(' ');
HJ.forEach((h, i) => { add(L, LI, i < 5 ? 200 : 400, `ما ترتيب حرف «${h}» في الترتيب الهجائي؟`, `${i + 1}`); add(L, LI, 400, `ما الحرف رقم ${i + 1} في الترتيب الهجائي؟`, `«${h}»`); });
const ABJ = [['أ', 1], ['ب', 2], ['ج', 3], ['د', 4], ['ه', 5], ['و', 6], ['ز', 7], ['ح', 8], ['ط', 9], ['ي', 10], ['ك', 20], ['ل', 30], ['م', 40], ['ن', 50], ['س', 60], ['ع', 70], ['ف', 80], ['ص', 90], ['ق', 100], ['ر', 200], ['ش', 300], ['ت', 400], ['ث', 500], ['خ', 600], ['ذ', 700], ['ض', 800], ['ظ', 900], ['غ', 1000]];
ABJ.forEach(([h, v]) => { add(L, LI, 600, `ما القيمة العددية لحرف «${h}» في حساب الجُمّل (الأبجدي)؟`, v); add(L, LI, 600, `ما الحرف الذي قيمته ${v} في حساب الجُمّل؟`, `«${h}»`); });

// ---------- output ----------
const out = Object.entries(cats).map(([n, c]) => ({ n, ic: c.ic, q: [...c.q.values()] }));
let total = 0; for (const c of out) { total += c.q.length; const lv = [200, 400, 600].map(p => c.q.filter(x => x[0] === p).length); console.log(c.n.padEnd(22), c.q.length, lv.join('/')); }
console.log('TOTAL', total);
fs.mkdirSync('bank', { recursive: true });
fs.writeFileSync('bank/index.json', JSON.stringify(out.map((c, i) => ({ id: i, n: c.n, ic: c.ic, count: c.q.length }))));
out.forEach((c, i) => fs.writeFileSync(`bank/c${i}.json`, JSON.stringify(c.q)));
fs.writeFileSync('bank/all.json', JSON.stringify(out));
fs.writeFileSync('rejected_countries.txt', REJ.join('\n'));
