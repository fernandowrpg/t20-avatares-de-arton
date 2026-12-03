// Compila src/avatares/*.json (gerados por tools/extrair.py) em packs/avatares e src/cenas/*.json em packs/cenas.
import { mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { compilePack } from "@foundryvtt/foundryvtt-cli";

const RAIZ = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SRC = join(RAIZ, "src", "avatares");
const TMP = join(RAIZ, ".build", "avatares");
const DESTINO = join(RAIZ, "packs", "avatares");
const STATS = { coreVersion: "13.351", systemId: "tormenta20", systemVersion: "1.5.015" };

rmSync(join(RAIZ, ".build"), { recursive: true, force: true });
mkdirSync(TMP, { recursive: true });
const arquivos = readdirSync(SRC).filter((f) => f.endsWith(".json")).sort();
if (!arquivos.length) {
	console.error("Nenhum avatar em src/avatares. Rode: python tools/extrair.py <PDF do Deuses de Arton>");
	process.exit(1);
}
arquivos.forEach((arquivo, i) => {
	const ator = JSON.parse(readFileSync(join(SRC, arquivo), "utf8"));
	ator.sort = (i + 1) * 100000;
	ator._stats = STATS;
	for (const item of ator.items) item._stats = STATS;
	writeFileSync(join(TMP, arquivo), JSON.stringify(ator, null, 2));
});
rmSync(DESTINO, { recursive: true, force: true });
await compilePack(TMP, DESTINO, { log: false });

// Cenas: a tela inicial "O Retorno dos Deuses" (src/cenas/*.json, escritas à mão).
const SRC_CENAS = join(RAIZ, "src", "cenas");
const TMP_CENAS = join(RAIZ, ".build", "cenas");
const DESTINO_CENAS = join(RAIZ, "packs", "cenas");
mkdirSync(TMP_CENAS, { recursive: true });
const cenas = readdirSync(SRC_CENAS).filter((f) => f.endsWith(".json")).sort();
cenas.forEach((arquivo, i) => {
	const cena = JSON.parse(readFileSync(join(SRC_CENAS, arquivo), "utf8"));
	cena.sort = (i + 1) * 100000;
	cena._stats = STATS;
	writeFileSync(join(TMP_CENAS, arquivo), JSON.stringify(cena, null, 2));
});
rmSync(DESTINO_CENAS, { recursive: true, force: true });
await compilePack(TMP_CENAS, DESTINO_CENAS, { log: false });
rmSync(join(RAIZ, ".build"), { recursive: true, force: true });
console.log(`Compêndios compilados: ${arquivos.length} avatar(es), ${cenas.length} cena(s).`);
