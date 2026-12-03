"""Arte do módulo a partir do PDF do Deuses de Arton:
 - assets/retratos/<chave>.webp: a ilustração de cada avatar (retrato da ficha e token);
 - assets/tela-inicial.webp: a tela inicial "O Retorno dos Deuses", com os 20 deuses em arco num céu cósmico.
Uso: python tools/arte.py "<PDF do Deuses de Arton>"
Depois rode de novo tools/extrair.py para as fichas apontarem para os retratos."""
import io, math, os, random, sys
from collections import Counter
import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETRATOS = os.path.join(RAIZ, "assets", "retratos")
SAIDA = os.path.join(RAIZ, "assets", "tela-inicial.webp")
W, H = 1920, 1080
random.seed(20)

DEUSES = {
	"aharadak": "#b3123a", "allihanna": "#4f8a3a", "arsenal": "#8c8f96", "azgher": "#e0a526",
	"hyninn": "#3f9e8f", "kallyadranoch": "#c0262d", "khalmyr": "#3b6fc4", "lena": "#d8cf9c",
	"lin-wu": "#c33b2e", "marah": "#e58fb5", "megalokk": "#8a5a2b", "nimb": "#9b4fd1",
	"oceano": "#1f7fa8", "sszzaas": "#3d8b3d", "tanna-toh": "#3a6ea5", "tenebra": "#6b3fa0",
	"thwor": "#8a2b1a", "thyatis": "#e8641c", "valkaria": "#c9a227", "wynna": "#6c5ce7",
}
# Da esquerda para a direita pelo arco; os três deuses da mesa ficam perto do centro, no alto.
ORDEM = ["thwor", "megalokk", "allihanna", "oceano", "lin-wu", "khalmyr", "valkaria", "azgher", "tenebra", "kallyadranoch",
	"tanna-toh", "aharadak", "lena", "thyatis", "marah", "wynna", "nimb", "hyninn", "sszzaas", "arsenal"]
# Cada deus ocupa 4 páginas do Capítulo 3, em ordem alfabética, a partir da página 150 do PDF.
PRIMEIRA_PAGINA = 150
ALFABETICA = sorted(DEUSES)


def extrair_retratos(caminho):
	doc = pymupdf.open(caminho)
	usos = Counter()
	for pagina in doc:
		for xref in {x[0] for x in pagina.get_images(full=True)}:
			usos[xref] += 1

	def imagem(xref):
		pix = pymupdf.Pixmap(doc, xref)
		if pix.n - pix.alpha > 3:
			pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
		mascara = doc.extract_image(xref).get("smask")
		if mascara:
			pix = pymupdf.Pixmap(pix, pymupdf.Pixmap(doc, mascara))
		return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")

	os.makedirs(RETRATOS, exist_ok=True)
	artes = {}
	for i, chave in enumerate(ALFABETICA):
		inicio = PRIMEIRA_PAGINA - 1 + 4 * i
		# Ilustrações exclusivas (usadas uma vez só no livro) e grandes, nas 4 páginas do deus.
		por_pagina = [[(x[0], x[2], x[3]) for x in doc[inicio + k].get_images(full=True) if usos[x[0]] == 1 and x[2] * x[3] > 150000] for k in range(4)]
		arte = None
		if por_pagina[0] and por_pagina[1] and por_pagina[0][0][2] == por_pagina[1][0][2]:
			# Ilustração em página dupla: as duas metades têm a mesma altura.
			esquerda, direita = imagem(por_pagina[0][0][0]), imagem(por_pagina[1][0][0])
			arte = Image.new("RGBA", (esquerda.width + direita.width, esquerda.height))
			arte.paste(esquerda, (0, 0))
			arte.paste(direita, (esquerda.width, 0))
		else:
			candidatas = sorted((c for pagina in por_pagina for c in pagina), key=lambda c: -c[1] * c[2])
			if candidatas:
				arte = imagem(candidatas[0][0])
		if arte is None:
			print(f"  sem ilustração: {chave}")
			continue
		caixa = arte.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
		arte = arte.crop(caixa)
		artes[chave] = arte
		retrato = arte.copy()
		retrato.thumbnail((1000, 1000), Image.LANCZOS)
		retrato.save(os.path.join(RETRATOS, f"{chave}.webp"), quality=86)
	print(f"Retratos: {len(artes)} em assets/retratos")
	return artes

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def compor_tela():
	global ceu
	# Céu
	ceu = Image.new("RGB", (W, H))
	px = ceu.load()
	for y in range(H):
		for x in range(0, W):
			d = math.hypot((x - W / 2) / W, (y - H * 0.55) / H)
			t = min(1, d * 1.6)
			px[x, y] = (int(24 * (1 - t) + 3 * t), int(16 * (1 - t) + 2 * t), int(52 * (1 - t) + 10 * t))
	neb = Image.new("RGB", (W, H), (0, 0, 0))
	dn = ImageDraw.Draw(neb)
	for nome in ORDEM * 2:
		r = random.randint(120, 320)
		x, y = random.randint(0, W), random.randint(0, H)
		c = rgb(DEUSES[nome])
		dn.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=tuple(v // 3 for v in c))
	neb = neb.filter(ImageFilter.GaussianBlur(110))
	ceu = ImageChops.add(ceu, neb)
	est = Image.new("L", (W, H), 0)
	de = ImageDraw.Draw(est)
	for _ in range(1100):
		x, y = random.random() * W, random.random() * H
		r = random.choice([0.6, 0.8, 1, 1, 1.4, 2])
		de.ellipse((x - r, y - r, x + r, y + r), fill=random.randint(90, 255))
	brilho = est.filter(ImageFilter.GaussianBlur(2.2))
	est = ImageChops.add(est, brilho)
	ceu = Image.composite(Image.new("RGB", (W, H), (255, 246, 225)), ceu, est)
	ceu = ceu.convert("RGBA")

	# Halo dourado central
	CX, CY = W // 2, int(H * 0.56)
	halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	dh = ImageDraw.Draw(halo)
	for r, a in [(330, 60), (250, 50), (170, 40)]:
		dh.ellipse((CX - r, CY - r, CX + r, CY + r), fill=(212, 175, 55, a))
	halo = halo.filter(ImageFilter.GaussianBlur(120))
	ceu.alpha_composite(halo)
	aneis = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	da = ImageDraw.Draw(aneis)
	for r, larg, a in [(352, 2, 200), (366, 1, 120), (338, 1, 90)]:
		da.ellipse((CX - r, CY - r, CX + r, CY + r), outline=(222, 188, 92, a), width=larg)
	for i in range(20):
		ang = math.radians(-90 + i * 18)
		x, y = CX + 352 * math.cos(ang), CY + 352 * math.sin(ang)
		c = rgb(DEUSES[ORDEM[i]])
		da.ellipse((x - 7, y - 7, x + 7, y + 7), fill=c + (255,), outline=(240, 210, 120, 255), width=2)
		x1, y1 = CX + 372 * math.cos(ang), CY + 372 * math.sin(ang)
		x2, y2 = CX + 404 * math.cos(ang), CY + 404 * math.sin(ang)
		da.line((x1, y1, x2, y2), fill=(222, 188, 92, 140), width=1)
	glow = aneis.filter(ImageFilter.GaussianBlur(6))
	ceu.alpha_composite(glow)
	ceu.alpha_composite(aneis)

	# Deuses em arco
	def figura(nome, altura):
		im = ARTES[nome]
		f = altura / im.height
		if im.width * f > altura * 1.35:
			f = altura * 1.35 / im.width
		return im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)

	posicoes = []
	N = len(ORDEM)
	for i, nome in enumerate(ORDEM):
		t = i / (N - 1)
		ang = math.radians(196 - t * 212)  # de baixo-esquerda, pelo alto, a baixo-direita
		x = CX + 820 * math.cos(ang)
		y = CY - 395 * math.sin(ang)
		prof = (math.sin(ang) + 0.35) / 1.35  # 1 no alto (longe), 0 nas pontas (perto)
		altura = int(370 - 150 * prof)
		posicoes.append((prof, nome, x, y, altura))

	for prof, nome, x, y, altura in sorted(posicoes, key=lambda p: -p[0]):
		im = figura(nome, altura)
		luz = 0.62 + 0.38 * (1 - prof)
		im = Image.merge("RGBA", (*ImageEnhance.Brightness(im.convert("RGB")).enhance(luz).split(), im.getchannel("A")))
		px0, py0 = int(x - im.width / 2), int(y - im.height * 0.62)
		cor = rgb(DEUSES[nome])
		aura = Image.new("RGBA", (W, H), (0, 0, 0, 0))
		sil = Image.new("RGBA", im.size, cor + (0,))
		sil.putalpha(im.getchannel("A").point(lambda v: int(v * 0.95)))
		aura.alpha_composite(sil, (px0, py0))
		aura = aura.filter(ImageFilter.GaussianBlur(22))
		ceu.alpha_composite(aura)
		ceu.alpha_composite(aura)
		ceu.alpha_composite(im, (px0, py0))

	# Vinheta
	vin = Image.new("L", (W, H), 0)
	dv = ImageDraw.Draw(vin)
	dv.ellipse((-W * 0.15, -H * 0.2, W * 1.15, H * 1.25), fill=255)
	vin = vin.filter(ImageFilter.GaussianBlur(160))
	escuro = Image.new("RGBA", (W, H), (2, 1, 8, 255))
	ceu = Image.composite(ceu, escuro, vin)

	# Título
	FONTES = "C:/Windows/Fonts/"
	titulo = ImageFont.truetype(FONTES + "palab.ttf", 96)
	sub = ImageFont.truetype(FONTES + "palai.ttf", 34)
	peq = ImageFont.truetype(FONTES + "pala.ttf", 22)

	def espacado(draw, cy, texto, fonte, esp, cor, sombra=None):
		larguras = [draw.textlength(c, font=fonte) for c in texto]
		total = sum(larguras) + esp * (len(texto) - 1)
		x = CX - total / 2
		for c, lw in zip(texto, larguras):
			draw.text((x, cy), c, font=fonte, fill=cor, anchor="lm")
			x += lw + esp

	camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	dt = ImageDraw.Draw(camada)
	espacado(dt, CY - 70, "O RETORNO", titulo, 14, (245, 222, 150, 255))
	espacado(dt, CY + 40, "DOS DEUSES", titulo, 14, (245, 222, 150, 255))
	sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	sombra.putalpha(camada.getchannel("A"))
	sombra = sombra.filter(ImageFilter.GaussianBlur(10))
	brilho_t = Image.new("RGBA", (W, H), (255, 200, 90, 0))
	brilho_t.putalpha(camada.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
	ceu.alpha_composite(sombra)
	ceu.alpha_composite(brilho_t)
	ceu.alpha_composite(camada)
	dt = ImageDraw.Draw(ceu)
	dt.line((CX - 230, CY + 118, CX - 40, CY + 118), fill=(212, 175, 55, 220), width=1)
	dt.line((CX + 40, CY + 118, CX + 230, CY + 118), fill=(212, 175, 55, 220), width=1)
	dt.regular_polygon((CX, CY + 118, 8), 4, fill=(240, 210, 120, 255))
	dt.text((CX, CY + 162), "O Panteão caminha sobre Endor", font=sub, fill=(236, 226, 245, 255), anchor="mm")
	espacado(dt, H - 34, "TORMENTA20  ·  ENDOR", peq, 5, (212, 175, 55, 200))

	ceu.convert("RGB").save(SAIDA, quality=88)
	print("Tela inicial: assets/tela-inicial.webp")


if __name__ == "__main__":
	if len(sys.argv) < 2:
		sys.exit(__doc__)
	ARTES = extrair_retratos(sys.argv[1])
	compor_tela()
