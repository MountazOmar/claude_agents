// Mesure un écran de la maquette, comme le verra la personne qui la tient. Lancé par maquette.py dans Firefox,
// une fois par écran et par largeur. Rend une liste de constats : { genre, ou, texte, valeur, voulu }.
async (ident) => {
  const CIBLE = 44;          // px : la largeur d'un pouce, seuil renforcé des WCAG 2.2 (2.5.5)
  const TEXTE = 12;          // px : plus petit, on plisse les yeux
  const SAISIE = 16;         // px : en dessous, un iPhone grossit la page dès qu'on touche le champ
  const CONTRASTE = 4.5, CONTRASTE_GRAND = 3;  // WCAG 2.2 (1.4.3)

  location.hash = '#' + ident;
  await new Promise((fin) => requestAnimationFrame(() => requestAnimationFrame(fin)));

  const affiches = [...document.querySelectorAll('.ecran')].filter((e) => getComputedStyle(e).display !== 'none');
  if (affiches.length !== 1 || affiches[0].id !== ident) return JSON.stringify({ affiches: affiches.map((e) => e.id) });
  const [ecran] = affiches;

  const constats = [];
  const nommer = (e) => e.tagName.toLowerCase() + [...e.classList].slice(0, 2).map((c) => '.' + c).join('');
  const dire = (texte) => {
    const net = (texte ?? '').replace(/\s+/g, ' ').trim();
    return net.length > 40 ? net.slice(0, 38).trimEnd() + '…' : net;
  };
  const noter = (genre, e, texte, valeur, voulu) => constats.push({ genre, ou: nommer(e), texte: dire(texte), valeur, voulu });
  const visible = (e) => {
    const { width, height } = e.getBoundingClientRect();
    return width > 1 && height > 1 && e.checkVisibility({ visibilityProperty: true, opacityProperty: true });
  };
  const parole = (e) => e.getAttribute('aria-label') || e.innerText || (!e.matches('[type="radio"], [type="checkbox"]') && e.value) || e.placeholder || e.name || '';

  const tenir = (e) => {
    for (let n = e; n && n !== ecran; n = n.parentElement) if (getComputedStyle(n).position === 'sticky') return n;
    return null;
  };

  // Les couleurs : le navigateur traduit lui-même n'importe quelle écriture en rouge, vert, bleu et opacité.
  const toile = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const connues = new Map();
  const couleur = (ecrite) => {
    if (!connues.has(ecrite)) {
      toile.clearRect(0, 0, 1, 1);
      toile.fillStyle = ecrite;
      toile.fillRect(0, 0, 1, 1);
      const [r, v, b, a] = toile.getImageData(0, 0, 1, 1).data;
      connues.set(ecrite, [r, v, b, a / 255]);
    }
    return connues.get(ecrite);
  };
  const poser = (dessus, dessous) => [0, 1, 2].map((i) => dessus[i] * dessus[3] + dessous[i] * (1 - dessus[3])).concat(1);
  const fond = (e) => {
    const couches = [];
    for (let n = e; n; n = n.parentElement) {
      const style = getComputedStyle(n);
      if (style.backgroundImage !== 'none') return null;  // une image : à juger à l'œil
      const c = couleur(style.backgroundColor);
      if (c[3] > 0) couches.push(c);
      if (c[3] === 1) break;
    }
    return couches.reduceRight((dessous, dessus) => poser(dessus, dessous), [255, 255, 255, 1]);
  };
  const clarte = (c) => {
    const [r, v, b] = c.map((x) => ((x /= 255) <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * v + 0.0722 * b;
  };
  const juger = (e, style, texte) => {
    const taille = parseFloat(style.fontSize);
    if (taille < TEXTE) noter('petit texte', e, texte, taille, TEXTE);
    const derriere = fond(e);
    if (!derriere || e.closest(':disabled, [aria-disabled="true"]')) return;
    let opacite = 1;
    for (let n = e; n; n = n.parentElement) opacite *= parseFloat(getComputedStyle(n).opacity);
    const [r, v, b, a] = couleur(style.color);
    const [clair, sombre] = [clarte(poser([r, v, b, a * opacite], derriere)), clarte(derriere)].sort((x, y) => y - x);
    const rapport = (clair + 0.05) / (sombre + 0.05);
    const voulu = taille >= 24 || (taille >= 18.66 && parseInt(style.fontWeight) >= 700) ? CONTRASTE_GRAND : CONTRASTE;
    if (rapport < voulu) noter('contraste', e, texte, Math.floor(rapport * 10) / 10, voulu);
  };

  // Les textes, puis ce qu'on lit dans les champs
  const textes = document.createTreeWalker(ecran, NodeFilter.SHOW_TEXT);
  while (textes.nextNode()) {
    const e = textes.currentNode.parentElement;
    if (textes.currentNode.data.trim() && !e.closest('option, script, style') && visible(e)) juger(e, getComputedStyle(e), textes.currentNode.data);
  }
  for (const e of ecran.querySelectorAll('input:not([type="hidden"], [type="radio"], [type="checkbox"], [type="range"]), select, textarea')) {
    if (!visible(e)) continue;
    const style = getComputedStyle(e);
    if (parseFloat(style.fontSize) < SAISIE) noter('saisie', e, parole(e), parseFloat(style.fontSize), SAISIE);
    if (e.value) juger(e, style, e.value);
    else if (e.placeholder) juger(e, { fontSize: style.fontSize, fontWeight: style.fontWeight, color: getComputedStyle(e, '::placeholder').color }, e.placeholder);
  }

  // Ce qu'on touche
  for (const e of ecran.querySelectorAll('a[href], button, input:not([type="hidden"]), select, textarea, summary, [role="button"]')) {
    const zone = (e.matches('[type="radio"], [type="checkbox"]') && (e.closest('label') ?? (e.id && ecran.querySelector(`label[for="${CSS.escape(e.id)}"]`)))) || e;
    if (!visible(zone)) continue;
    const dansUnePhrase = getComputedStyle(e).display === 'inline' && [...e.parentElement.childNodes].some((n) => n.nodeType === 3 && /\p{L}{2}/u.test(n.data));
    const { width, height } = zone.getBoundingClientRect();
    if (!dansUnePhrase && Math.min(width, height) < CIBLE - 0.5) noter('cible', zone, parole(zone), `${Math.round(width)} × ${Math.round(height)}`, CIBLE);
  }
  for (const e of ecran.querySelectorAll('a[href], button')) {  // deux barres collées au même endroit se recouvrent
    const barre = tenir(e);
    if (!barre || !visible(e)) continue;
    const { left, top, width, height } = e.getBoundingClientRect();
    const dessus = document.elementFromPoint(left + width / 2, top + height / 2);
    if (dessus && !barre.contains(dessus)) noter('recouvert', e, parole(e), `« ${dire(parole(dessus)) || nommer(dessus)} »`);
  }
  const principal = ecran.querySelector('a.bouton:not(.secondaire, .discret, .petit)');
  if (principal && visible(principal) && principal.getBoundingClientRect().bottom > innerHeight + 1) noter('sous le bas', principal, parole(principal));

  // Ce qui dépasse, se coupe ou sort du cadre
  const deborde = (e) => {
    const { left, right, width } = e.getBoundingClientRect();
    return width > 0 && (right > innerWidth + 1 || left < -1);
  };
  const defile = (e) => ['auto', 'scroll'].includes(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 1;
  const tous = [...ecran.querySelectorAll('*')].filter((e) => !e.closest('svg') || e.tagName === 'svg');
  if (document.documentElement.scrollWidth > innerWidth + 1) {
    const fautifs = tous.filter((e) => deborde(e) && ![...e.children].some(deborde) && !tous.some((p) => p !== e && p.contains(e) && defile(p)));
    for (const e of fautifs.length ? fautifs.slice(0, 3) : [ecran]) noter('débordement', e, parole(e), document.documentElement.scrollWidth, innerWidth);
  }
  for (const e of tous) {
    const style = getComputedStyle(e);
    if (style.position === 'fixed' && visible(e)) noter('fixe', e, parole(e));
    if (defile(e)) noter('défile de côté', e, parole(e));
    else if (style.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1) noter('texte coupé', e, parole(e));
    if (e.tagName === 'IMG' && e.complete && !e.naturalWidth) noter('image absente', e, e.alt);
  }

  return JSON.stringify({ affiches: [ident], constats, hauteur: document.documentElement.scrollHeight });
}
