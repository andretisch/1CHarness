#!/usr/bin/env node
/** Unit check: TOiR-style names rank above generic catalogs in probe selection. */
function scoreMapCandidate(entry, configurationName) {
  const name = String(entry.name || "");
  const kind = String(entry.kind || "");
  let score = 0;
  if (/торо/i.test(name)) score += 100;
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

const toro = { fullName: "Документ.ТОРО_ВыявленныеДефекты", kind: "Документ", name: "ТОРО_ВыявленныеДефекты" };
const generic = { fullName: "Справочник.Валюты", kind: "Справочник", name: "Валюты" };
const cfg = "ТехническоеОбслуживаниеИРемонты20";
if (scoreMapCandidate(toro, cfg) <= scoreMapCandidate(generic, cfg)) {
  console.error("FAIL: ТОРО document should outrank generic catalog");
  process.exit(1);
}
const ranked = [generic, toro].sort((a, b) => scoreMapCandidate(b, cfg) - scoreMapCandidate(a, cfg));
if (ranked[0].name !== "ТОРО_ВыявленныеДефекты") {
  console.error("FAIL: sort order", ranked.map((x) => x.name));
  process.exit(1);
}
console.log("OK: map discovery candidate scoring (ТОРО_ priority)");