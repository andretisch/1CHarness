#!/usr/bin/env node
/** Unit check: probe ordering is kind-based and configuration-agnostic. */
function scoreMapCandidate(entry) {
  const kind = String(entry.kind || "");
  let score = 0;
  if (kind === "Документ") score += 40;
  else if (kind === "Справочник") score += 30;
  else if (kind === "РегистрНакопления") score += 25;
  else if (kind === "РегистрСведений") score += 20;
  return score;
}
function compareMapProbeCandidates(a, b) {
  const ds = scoreMapCandidate(b) - scoreMapCandidate(a);
  if (ds !== 0) return ds;
  return String(a.fullName || "").localeCompare(String(b.fullName || ""), "ru");
}

const doc = {
  fullName: "Документ.ЗаказПокупателя",
  kind: "Документ",
  name: "ЗаказПокупателя",
};
const catalog = { fullName: "Справочник.Валюты", kind: "Справочник", name: "Валюты" };

if (scoreMapCandidate(doc) <= scoreMapCandidate(catalog)) {
  console.error("FAIL: document should outrank catalog by kind score");
  process.exit(1);
}
const ranked = [catalog, doc].sort((a, b) => compareMapProbeCandidates(a, b));
if (ranked[0].kind !== "Документ") {
  console.error("FAIL: sort order", ranked.map((x) => x.fullName));
  process.exit(1);
}
const tieA = { fullName: "Документ.А", kind: "Документ", name: "А" };
const tieB = { fullName: "Документ.Б", kind: "Документ", name: "Б" };
if (compareMapProbeCandidates(tieA, tieB) >= 0) {
  console.error("FAIL: fullName tie-break should sort А before Б");
  process.exit(1);
}
console.log("OK: map discovery candidate scoring (kind + fullName tie-break)");