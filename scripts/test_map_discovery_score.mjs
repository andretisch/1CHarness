#!/usr/bin/env node
/** Unit check: probe ordering is kind-based and name-agnostic. */
function scoreMapCandidate(entry, configurationName) {
  const kind = String(entry.kind || "");
  let score = 0;
  if (kind === "Документ") score += 40;
  else if (kind === "Справочник") score += 30;
  else if (kind === "РегистрНакопления") score += 25;
  else if (kind === "РегистрСведений") score += 20;
  if (/Небольшой|УправлениеНебольшой|УНФ/i.test(configurationName)) {
    const unf = ["РегистрНакопления.Запасы"];
    if (unf.includes(entry.fullName)) score += 50;
  }
  return score;
}
function compareMapProbeCandidates(a, b, configurationName) {
  const ds = scoreMapCandidate(b, configurationName) - scoreMapCandidate(a, configurationName);
  if (ds !== 0) return ds;
  return String(a.fullName || "").localeCompare(String(b.fullName || ""), "ru");
}

const doc = {
  fullName: "Документ.ЗаказПокупателя",
  kind: "Документ",
  name: "ЗаказПокупателя",
};
const catalog = { fullName: "Справочник.Валюты", kind: "Справочник", name: "Валюты" };
const cfg = "СамописнаяКонфигурацияДемо";

if (scoreMapCandidate(doc, cfg) <= scoreMapCandidate(catalog, cfg)) {
  console.error("FAIL: document should outrank catalog by kind score");
  process.exit(1);
}
const ranked = [catalog, doc].sort((a, b) => compareMapProbeCandidates(a, b, cfg));
if (ranked[0].kind !== "Документ") {
  console.error("FAIL: sort order", ranked.map((x) => x.fullName));
  process.exit(1);
}
const tieA = { fullName: "Документ.А", kind: "Документ", name: "А" };
const tieB = { fullName: "Документ.Б", kind: "Документ", name: "Б" };
if (compareMapProbeCandidates(tieA, tieB, cfg) >= 0) {
  console.error("FAIL: fullName tie-break should sort А before Б");
  process.exit(1);
}
console.log("OK: map discovery candidate scoring (kind + fullName tie-break)");