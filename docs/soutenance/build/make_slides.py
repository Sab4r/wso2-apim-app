"""Soutenance (15 min, CDC §10): 15 slides 16:9, sober design, speaker notes on every slide."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CAP = os.path.join(ROOT, 'captures')
FIG = os.path.join(ROOT, 'rapport', 'figures')
NAVY = RGBColor(0x1F, 0x38, 0x64)
ACCENT = RGBColor(0x2B, 0x6C, 0xB0)
GREY = RGBColor(0x55, 0x5F, 0x6D)
LIGHT = RGBColor(0xF3, 0xF6, 0xFA)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height
total = 15
state = {'n': 0}


def text(slide, x, y, w, h, s, size=18, bold=False, color=GREY, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    lines = s if isinstance(s, list) else [s]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = 'Calibri'
        p.space_after = Pt(6)
    return tb


def bullets(slide, x, y, w, h, items, size=18):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = '•  ' + it
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0x26, 0x2B, 0x33)
        r.font.name = 'Calibri'
        p.space_after = Pt(10)
    return tb


def frame(title, section, notes):
    state['n'] += 1
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.95))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    text(s, Inches(0.5), Inches(0.14), Inches(10.5), Inches(0.7), title, 28, True, RGBColor(0xFF, 0xFF, 0xFF))
    text(s, Inches(10.3), Inches(0.28), Inches(2.8), Inches(0.5), section, 13, False, RGBColor(0xC9, 0xD6, 0xEA), PP_ALIGN.RIGHT)
    text(s, Inches(0.5), H - Inches(0.45), Inches(9), Inches(0.35),
         'Chaîne CI/CD GitOps — WSO2 API Manager 4.7.0 — tag 0.6.0', 10, False, GREY)
    text(s, W - Inches(1.5), H - Inches(0.45), Inches(1.0), Inches(0.35), f'{state["n"]} / {total}', 10, False, GREY, PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def pic(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(path, x, y, width=w, height=h)


def caption(slide, x, y, w, s):
    text(slide, x, y, w, Inches(0.4), s, 11, False, GREY, PP_ALIGN.CENTER)


# 1 Title
state['n'] += 1
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
text(s, Inches(0.8), Inches(2.0), Inches(11.7), Inches(1.0), 'Chaîne CI/CD DevSecOps et déploiement GitOps', 40, True, RGBColor(0xFF, 0xFF, 0xFF))
text(s, Inches(0.8), Inches(3.0), Inches(11.7), Inches(0.8), 'WSO2 API Manager 4.7.0 personnalisé — Jenkins, SonarQube, Nexus, Argo CD, Minikube', 22, False, RGBColor(0xC9, 0xD6, 0xEA))
text(s, Inches(0.8), Inches(4.6), Inches(11.7), Inches(1.2), ['Saber Nciri — 5ᵉ année Cloud & Cybersécurité — 2026-2027',
     'Version livrée : tag 0.6.0 (commit 4840f02be) · image sab4r/wso2am-custom:4.7.0_0.6.0'], 16, False, RGBColor(0xFF, 0xFF, 0xFF))
s.notes_slide.notes_text_frame.text = ("Bonjour. Je présente la chaîne CI/CD DevSecOps que j'ai construite autour de WSO2 API Manager : "
    "du commit jusqu'à l'exploitation sur Kubernetes, en GitOps. Plan : contexte, intégration continue et tests, qualité et livraison, "
    "déploiement, puis supervision et conclusion. Tout ce que je montre vient de builds réels, référencés par leur numéro.")

# 2 Contexte
s = frame('Contexte et point de départ', 'Présentation · 3 min',
          "Le produit : une image WSO2 API Manager avec nos surcharges React. Au départ, l'audit a trouvé un build cassé, une étape GitOps "
          "qui visait un fichier inexistant, un mot de passe admin en clair et surtout un jeton Docker Hub réel dans l'historique Git, que j'ai fait révoquer. "
          "Aucun test, base H2, aucune supervision. L'objectif était de couvrir E01 à E12 avec des preuves réelles.")
bullets(s, Inches(0.6), Inches(1.3), Inches(6.2), Inches(5.5), [
    'Produit : image WSO2 APIM 4.7.0 + surcharges React (Publisher, DevPortal)',
    '4 dépôts : application, chart Helm (source de vérité), pipelines Gitflow, plateforme',
    'Audit phase 0 : build cassé, GitOps inopérant, mot de passe en clair',
    'Jeton Docker Hub réel dans l\'historique → révoqué, gitleaks systématique',
    'Ni tests, ni MySQL, ni supervision au départ'], 18)
pic(s, os.path.join(CAP, '18a-wso2-devportal-branding.png'), Inches(7.1), Inches(1.4), w=Inches(5.7))
caption(s, Inches(7.1), Inches(5.4), Inches(5.7), 'DevPortal déployé, footer de marque (surcharge React)')

# 3 Architecture
s = frame('Architecture cible : GitOps', 'Présentation · 3 min',
          "Principe : Jenkins construit, teste et publie, mais ne déploie jamais. Il écrit le tag d'image dans le dépôt Helm et Argo CD réconcilie le cluster. "
          "Jenkins n'a qu'un compte en lecture seule dans le cluster. Toute la plateforme est en code : scripts, Jenkins as Code, Applications Argo CD.")
pic(s, os.path.join(FIG, 'fig-architecture-slide.png'), Inches(0.4), Inches(1.0), w=Inches(12.5))
text(s, Inches(0.6), Inches(6.35), Inches(12.1), Inches(0.5),
     'Jenkins construit, teste et publie — il ne déploie jamais : il écrit le tag dans Git, Argo CD applique (moindre privilège).',
     16, True, ACCENT, PP_ALIGN.CENTER)

# 4 Gitflow
s = frame('Gitflow et protection des branches (E01)', 'CI et tests · 4 min',
          "Gitflow sur les 4 dépôts, version portée par le fichier VERSION et vérifiée à l'étape Init. Toute modification passe par une PR. "
          "Les rulesets imposent la PR et le check Jenkins ; seule la GitHub App peut pousser le commit GitOps. La release 0.6.0 a été produite par les pipelines Gitflow.")
pic(s, os.path.join(CAP, '01d-branch-rulesets.png'), Inches(0.6), Inches(1.25), w=Inches(7.6))
bullets(s, Inches(8.5), Inches(1.4), Inches(4.4), Inches(5), [
    'main / develop / feature / release / hotfix',
    'VERSION 4.7.0+0.6.0 contrôlée par Init',
    'PR obligatoire + check Jenkins requis',
    'Release 0.6.0 : release → production → tag'], 17)

# 5 Pipeline
s = frame('Le pipeline Jenkins (E02, E03)', 'CI et tests · 4 min',
          "Déclenchement par webhook. Le pipeline est déclaratif ; chaque étape publie un GitHub Check. Les étapes lourdes sont sous un verrou "
          "« un seul gros process » à la suite d'un incident mémoire. Les PR vont jusqu'au smoke test ; develop et main publient et déploient.")
pic(s, os.path.join(CAP, '02b-jenkins-develop-full-pipeline.png'), Inches(0.6), Inches(1.15), w=Inches(8.3))
bullets(s, Inches(9.1), Inches(1.4), Inches(3.9), Inches(5), [
    'Webhook < 1 min',
    'Un GitHub Check par étape',
    'Verrou heavy : build, Trivy, intégration',
    'PR : jusqu\'au smoke test', 'develop/main : publication + déploiement'], 16)

# 6 Tests
s = frame('Tests unitaires et d\'intégration (E04, E05)', 'CI et tests · 4 min',
          "14 tests Jest sur les surcharges React, dont des cas d'erreur ; l'un d'eux a trouvé un vrai bug, un hook React dans une classe. "
          "12 tests sur le chart Helm. En intégration, une vraie pile WSO2 + MySQL : on crée une API par l'API REST et on vérifie la ligne dans la table AM_API.")
pic(s, os.path.join(CAP, '05b-integration-tests-local.png'), Inches(0.6), Inches(1.25), w=Inches(7.9))
bullets(s, Inches(8.8), Inches(1.4), Inches(4.2), Inches(5), [
    '14 tests Jest, couverture 76,8 % (Sonar : 67 %)',
    '12 tests helm-unittest',
    '4 scénarios WSO2 + MySQL : création d\'API + ligne AM_API, DevPortal, 401, 400',
    'Rapports JUnit séparés'], 16)

# 7 Blocage
s = frame('Un test rouge bloque tout', 'CI et tests · 4 min',
          "Démonstration : une assertion cassée sur une PR. Build PR-6 numéro 1 : l'étape Unit Tests échoue, toutes les étapes suivantes sont sautées, "
          "le GitHub Check est en échec et le ruleset empêche la fusion. La PR a été fermée sans fusion.")
pic(s, os.path.join(CAP, '04c-demo-failing-stage-view.png'), Inches(0.5), Inches(1.2), w=Inches(6.3))
pic(s, os.path.join(CAP, '04b-demo-failing-pr-checks.png'), Inches(6.95), Inches(1.2), w=Inches(5.9))
caption(s, Inches(0.5), Inches(5.6), Inches(12.3), 'Build PR-6 #1 : Unit Tests en échec, étapes aval sautées — check unit-tests en échec sur la PR #6')

# 8 Sonar
s = frame('Qualité : SonarQube avant / après (E06)', 'Qualité et livraison · 3 min',
          "Avant : 1 bug et 3 vulnérabilités. Le bug était réel : un « cd » parasite qui aurait cassé le build de la surcharge Admin. "
          "Après corrections et deux exceptions justifiées : notes A partout, Quality Gate passé. Le Quality Gate est bloquant dans le pipeline.")
pic(s, os.path.join(CAP, '07-sonar-before.png'), Inches(0.5), Inches(1.2), w=Inches(6.1))
pic(s, os.path.join(CAP, '08-sonar-after.png'), Inches(6.75), Inches(1.2), w=Inches(6.1))
caption(s, Inches(0.5), Inches(5.3), Inches(6.1), 'Avant (PR-7 #1) : sécurité D, fiabilité C')
caption(s, Inches(6.75), Inches(5.3), Inches(6.1), 'Après (main #3) : notes A, Quality Gate Passed')

# 9 Securite
s = frame('Sécurité : des scans qui bloquent (E11)', 'Qualité et livraison · 3 min',
          "Dependency-Check a bloqué PR-7 numéro 1 sur uuid, CVSS 7,5 : j'ai corrigé par un override plutôt que d'exempter. Trivy a bloqué PR-7 numéro 2 "
          "sur trois CVE critiques dans des JAR de WSO2 lui-même : non corrigeables chez nous, elles sont exceptées jusqu'en février 2027, avec justification et contrôles compensatoires. gitleaks : aucune fuite.")
pic(s, os.path.join(CAP, '12b-dc-trivy-blocked.png'), Inches(0.5), Inches(1.15), w=Inches(12.3))
pic(s, os.path.join(CAP, '21-gitleaks-no-leaks.png'), Inches(0.5), Inches(4.65), w=Inches(5.0))
bullets(s, Inches(5.9), Inches(4.75), Inches(7.0), Inches(2.2), [
    'DC : PR-7 #1 bloqué (uuid, CVSS 7,5) → corrigé par override',
    'Trivy : PR-7 #2 bloqué (3 CRITICAL amont WSO2) → exceptions datées',
    'gitleaks : aucune fuite ; secrets hors Git (JCasC, Secrets K8s)'], 15)

# 10 Livraison
s = frame('Livraison : Nexus et Docker Hub (E07, E08)', 'Qualité et livraison · 3 min',
          "Le zip Maven apim-customization contient les portails compilés, la configuration et la version. Snapshot depuis develop, release 0.6.0 depuis main. "
          "L'image est publiée avec le SHA du commit en snapshot, et en 4.7.0_0.6.0 plus latest pour la release.")
pic(s, os.path.join(CAP, '10-nexus-snapshot-release.png'), Inches(0.5), Inches(1.25), w=Inches(6.4))
pic(s, os.path.join(CAP, '11-dockerhub-tags.png'), Inches(7.05), Inches(1.25), w=Inches(5.8))
caption(s, Inches(0.5), Inches(4.3), Inches(6.4), 'Nexus : release 0.6.0 + snapshots')
caption(s, Inches(7.05), Inches(4.4), Inches(5.8), 'Docker Hub : tags versionnés')

# 11 Deploiement
s = frame('Déploiement GitOps WSO2 + MySQL (E09, bonus)', 'Déploiement · 3 min',
          "Argo CD synchronise le chart : WSO2 et un MySQL en StatefulSet avec PVC, secrets dans un Secret Kubernetes créé hors Git. "
          "Après chaque déploiement, des smoke tests vérifient la santé et un vrai appel métier. J'ai supprimé le pod MySQL : les données sont restées.")
pic(s, os.path.join(CAP, '14-argocd-app-tree.png'), Inches(0.5), Inches(1.2), w=Inches(6.3))
pic(s, os.path.join(CAP, '15a-k8s-mysql-persistence.png'), Inches(6.95), Inches(1.2), w=Inches(5.9))
caption(s, Inches(0.5), Inches(5.3), Inches(12.3), 'Argo CD Synced / Healthy — ressources, smoke tests et persistance MySQL après suppression du pod')

# 12 Rollback
s = frame('Rollback par Git', 'Déploiement · 3 min',
          "En GitOps, on revient en arrière dans Git. Démonstration : un tag d'image cassé est poussé ; rollback.sh fait un git revert avec skip ci, et Argo CD revient "
          "à l'image saine. Pas de boucle possible : le revert est dans le dépôt Helm, qui ne relance pas le pipeline applicatif. En cas d'échec des smoke tests, c'est automatique.")
pic(s, os.path.join(CAP, '17b-rollback-after.png'), Inches(0.5), Inches(1.25), w=Inches(8.0))
bullets(s, Inches(8.8), Inches(1.4), Inches(4.2), Inches(5), [
    'Tag cassé bad0000 → pod en échec',
    'rollback.sh : git revert [skip ci]',
    'Argo CD : retour à 6f10ed244',
    'Automatique si les smoke post-déploiement échouent'], 16)

# 13 Supervision
s = frame('Supervision et alerte (E10)', 'Supervision · 2 min',
          "Prometheus, Grafana et un blackbox exporter, déployés par Argo CD, sans modifier l'image WSO2. Le dashboard suit la disponibilité, la latence, "
          "le CPU, la mémoire et les redémarrages. Test : WSO2 à zéro réplica, l'alerte WSO2APIMDown passe en Firing, puis se résout quand Argo CD restaure le pod.")
pic(s, os.path.join(CAP, '20e-grafana-wso2-recovered.png'), Inches(0.5), Inches(1.2), w=Inches(7.3))
pic(s, os.path.join(CAP, '20a-prometheus-alert-firing.png'), Inches(8.0), Inches(1.2), w=Inches(4.9))
caption(s, Inches(0.5), Inches(5.95), Inches(7.3), 'Dashboard : coupure 13:15–13:20 pendant le test')
caption(s, Inches(8.0), Inches(4.5), Inches(4.9), 'WSO2APIMDown : FIRING')

# 14 Bilan E01-E12
s = frame('Bilan : exigences E01 à E12', 'Conclusion · 2 min',
          "Toutes les exigences sont démontrées par des builds réels, dont la release main numéro 3, verte de bout en bout. Les incidents ont chacun donné une correction durable : "
          "--load, verrou mémoire, budget de démarrage, mémoire de Grafana, verrou Sonar.")
rows = [('E01', 'Gitflow, rulesets', 'E07', 'Nexus snapshot + release'), ('E02', 'Webhook smee', 'E08', 'Image, compose, Trivy'),
        ('E03', 'Pipeline, GitHub Checks', 'E09', 'WSO2 + MySQL, rollback'), ('E04', '14 Jest, blocage PR-6 #1', 'E10', 'Grafana, alerte testée'),
        ('E05', 'WSO2 + MySQL, 4 scénarios', 'E11', 'gitleaks, DC, Trivy'), ('E06', 'Sonar avant/après, QG', 'E12', 'Runbook')]
tbl = s.shapes.add_table(len(rows) + 1, 4, Inches(0.6), Inches(1.3), Inches(12.1), Inches(4.2)).table
for j, hdr in enumerate(['Exig.', 'Preuve', 'Exig.', 'Preuve']):
    tbl.cell(0, j).text = hdr
for i, r in enumerate(rows, start=1):
    for j, v in enumerate(r):
        tbl.cell(i, j).text = ('✅ ' + v) if j in (0, 2) else v
for i in range(len(rows) + 1):
    for j in range(4):
        for p in tbl.cell(i, j).text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(15)
tbl.columns[0].width = tbl.columns[2].width = Inches(1.2)
tbl.columns[1].width = tbl.columns[3].width = Inches(4.85)
text(s, Inches(0.6), Inches(5.7), Inches(12.1), Inches(0.6), 'Bonus : Helm + GitOps Argo CD — release de référence : main #3 (tag 0.6.0), vert de bout en bout', 16, True, ACCENT)

# 15 Conclusion
s = frame('Conclusion et perspectives', 'Conclusion · 2 min',
          "En résumé : des contrôles qui bloquent vraiment, une livraison reproductible et un déploiement piloté par Git. Limites : une seule instance WSO2, "
          "trois CVE amont exceptées, SonarQube Community. Prochaines étapes : environnements séparés, secrets externes, signature d'images. Merci, je suis prêt pour vos questions.")
bullets(s, Inches(0.6), Inches(1.4), Inches(6.0), Inches(5), [
    'Contrôles bloquants démontrés : test, DC, Trivy, Quality Gate',
    'Livraison versionnée : Nexus + Docker Hub',
    'GitOps : Git = vérité, rollback par revert',
    'Plateforme 100 % en code, reproductible'], 18)
text(s, Inches(7.0), Inches(1.4), Inches(5.8), Inches(0.5), 'Perspectives', 20, True, NAVY)
bullets(s, Inches(7.0), Inches(2.0), Inches(5.8), Inches(4.5), [
    'Environnements staging / production séparés',
    'Secrets externes (Vault, External Secrets)',
    'Signature d\'image (cosign) + SBOM',
    'WSO2 en haute disponibilité',
    'Mise à jour WSO2 → levée des exceptions Trivy'], 17)

assert state['n'] == total, state['n']
out = os.path.join(ROOT, 'soutenance', 'soutenance.pptx')
prs.save(out)
print('saved', out)
