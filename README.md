# Statistiques réseaux sociaux · ForgeMe

Espace de suivi mensuel des performances Facebook, Instagram, Meta Ads et TikTok Ads de l'application ForgeMe, préparé par Sarah Beets, community manager.

La page est protégée par un mot de passe : les chiffres sont chiffrés (AES-256) et ne s'affichent qu'une fois le mot de passe saisi. Le mot de passe n'est jamais enregistré dans ce dépôt.

## Organisation

| Élément | Rôle |
|---|---|
| `index.html` | la page vue par le client (mois validés uniquement) |
| `apercu/index.html` | la version d'aperçu, avec les mois en attente de validation |
| `data/donnees.enc` | toutes les données, chiffrées |
| `src/` | modèle de la page, polices (Inter, Gochi Hand) et mascottes de la charte ForgeMe |
| `scripts/` | outils de mise à jour |

## Mise à jour mensuelle

Toutes les commandes demandent le mot de passe dans la variable `FM_MOT_DE_PASSE`.

1. `python3 scripts/metricool.py requetes AAAA-MM` donne la période et les métriques à exporter pour la marque FORGE ME (ajouter `--jusqu-au AAAA-MM-JJ` pour un mois en cours). Les campagnes Meta (`campagnes_meta`) se demandent sur la période indiquée dans `periodes_decalees`, un jour plus tôt, parce que Metricool date leurs chiffres un jour après leur diffusion (vérifié en décembre 2026 avec les chiffres par jour du compte publicitaire).
2. Les réponses brutes sont enregistrées dans un dossier de travail (hors du dépôt), un fichier par requête, y compris `instagram_plus`, les reels Facebook et Instagram, les stories, la publicité (`publicite`, `campagnes_meta`, `campagnes_tiktok`), les répartitions d'audience (`audience_*`), les concurrents (`concurrents_*`) et les hashtags (`hashtags_instagram`).
3. `python3 scripts/metricool.py preparer AAAA-MM --brut DOSSIER --sortie mois.json` calcule les indicateurs, les courbes d'abonnés jour par jour et les classements.
4. Les chiffres publicitaires détaillés relevés dans le Gestionnaire de publicités Meta et dans TikTok Ads Manager (résultats, installations, répétition, vues vidéo, tableaux des campagnes et des publicités) sont ajoutés dans `mois.json`, puis les textes (analyses, recommandations, titres des publications, bilan) y sont rédigés et `python3 scripts/donnees.py verifier mois.json` contrôle le tout.
5. `python3 scripts/donnees.py ajouter-mois mois.json` puis `python3 scripts/build.py` : le mois apparaît dans l'aperçu.
6. Après validation : `python3 scripts/donnees.py publier AAAA-MM` puis `python3 scripts/build.py`.

## Actualisation d'un mois déjà rédigé (mise à jour quotidienne)

1. Exporter les mêmes requêtes Metricool jusqu'à la veille (`requetes AAAA-MM --jusqu-au AAAA-MM-JJ`).
2. `python3 scripts/metricool.py actualiser AAAA-MM --brut DOSSIER --sortie mois.json --jusqu-au AAAA-MM-JJ` reprend les chiffres frais (organique, campagnes et installations), garde les titres et les textes déjà écrits et liste les changements.
3. Mettre à jour dans `mois.json` les textes qui citent des chiffres, puis `donnees.py verifier`, `donnees.py ajouter-mois` et `build.py`.

Sans date `--jusqu-au` (ou avec le dernier jour du mois), la mention « mois en cours » disparaît. Les vidéos Facebook sans légende que Metricool classe en posts sont comptées comme des reels (`facebook_videos_sans_texte_en_reels` dans `config.json`, vérifié dans Meta Business Suite).

Le jour même, Metricool ne synchronise parfois qu'une partie des chiffres pub (le 25 novembre 2026, 238 impressions Meta pour 726 personnes touchées). `actualiser` affiche alors une alerte et les chiffres du jour sont relevés dans le Gestionnaire de publicités Meta et dans TikTok Ads Manager. Il signale aussi un écart entre la dépense Meta du compte et la somme des campagnes, plus de clics sur le lien que de clics, ou une portée du compte plus grande que la somme des portées des campagnes, qu'il écarte alors de la page avec la répétition. Les noms de campagne affichés retirent « BROUILLON » et le montant en fin de nom, ou reprennent le nom choisi dans `noms_campagnes` (`config.json`).

Les tableaux publicité par publicité (`ads.meta.ads`, `ads.tiktok.ads`) et les blocs complémentaires de la partie pub (`ads.extra` avec `tag`, `title`, `note`, `theme` à `meta` ou `tiktok` et un tableau `table`, ou `kind` à `planning` pour un planning) sont relevés dans les gestionnaires de publicités, puisque Metricool ne remonte pas le détail par publicité pour ce compte. `actualiser` les garde tels quels. Pendant un mois en cours, seuls les abonnés sont comparés au mois précédent et les courbes d'abonnés jour par jour partent du dernier relevé du mois précédent. Les stories Instagram qui n'ont encore ni portée ni impressions (celles publiées la veille) restent hors du tableau et des cartes jusqu'à la mise à jour suivante. Le tableau des stories garde jusqu'à 16 lignes, de quoi montrer toutes les stories d'un mois. Le solde des abonnés Instagram vient toujours des relevés d'abonnés, et les abonnés gagnés et perdus (donnés par Instagram à partir de 100 abonnés, parfois pour une partie des jours seulement) ne s'affichent que s'ils existent pour chaque jour du mois.

## Page d'une campagne publicitaire

Une campagne qui court sur plusieurs mois (la campagne de lancement démarrée le 25 novembre 2026, avec le test S1 du 25 novembre au 1er décembre) a sa propre page, choisie dans le menu du haut sous « Publicité » ou avec l'adresse `#pub-<id>`. Elle réunit toutes les phases sans coupure entre les mois. Les pages mensuelles gardent seulement les chiffres pub du mois (cartes et tableau des campagnes) avec un lien vers la page de la campagne, affiché dans chaque mois qui touche la période de la campagne.

1. La campagne est décrite dans un fichier `campagne.json` (hors du dépôt) avec `id`, `status`, `title`, `short` (libellé du menu), `start`, `end` une fois terminée, `until` et `untilNote` tant qu'elle tourne, `periodLabel`, `linkNote` (texte du lien depuis les mois), `plan` (section « Planning de départ » en tête de page avec `title`, `note` et `blocks`, ici le tableau des budgets prévus par phase), puis `overview` (cartes `kpi` installations, dépensé, coût par installation et impressions avec leur `sub`, `note`, `blocks`), `ads.meta` et `ads.tiktok` (`sub`, `kpi`, `note`, `campaigns`, `ads`, `extra`) et `suite` (`title`, `sub`, `analysis`, `blocks`).
2. Les blocs (`blocks`, `extra`) prennent `tag`, `title`, `note`, `theme`, un tableau `table` (`kind` à `annonces` ou `planning`), une frise `frise` ou des analyses `analysis`. La frise accepte autant de phases que nécessaire (au-delà de quatre, les colonnes se resserrent), une case à 0 € s'affiche en pointillés discrets, l'état `pause` marque une phase sans diffusion et le champ `attendu` d'une phase affiche les installations attendues sous son total. Pour une phase `encours`, les installations déjà obtenues dans les cases s'affichent sous le total avec celles attendues (« 15 installations sur 60 attendues »). Une ligne de tableau avec `bold` est une ligne de total, elle n'est jamais mise en avant comme meilleure valeur.
3. `python3 scripts/donnees.py verifier campagne.json`, `python3 scripts/donnees.py ajouter-campagne campagne.json` puis `python3 scripts/build.py`. Une campagne en `draft` n'apparaît que dans l'aperçu, `donnees.py publier <id>` la rend visible.

Chaque matin pendant la campagne, les chiffres des phases en cours sont relevés dans le Gestionnaire de publicités Meta et dans TikTok Ads Manager depuis le début de la campagne, puis reportés dans `campagne.json` (cartes, tableau par réseau et par système, frise, tableaux par vidéo) en plus de la page du mois.

Pour un nouveau dépôt, `python3 scripts/donnees.py initialiser base.json` crée les données chiffrées à partir d'un fichier contenant l'auteur et l'historique des abonnés.

Dépendance Python : `cryptography`.

## Changer le mot de passe

1. `FM_MOT_DE_PASSE=ancien FM_NOUVEAU_MOT_DE_PASSE=nouveau python3 scripts/donnees.py changer-mot-de-passe`
2. `FM_MOT_DE_PASSE=nouveau python3 scripts/build.py`

Les personnes restées connectées devront saisir le nouveau mot de passe à leur prochaine visite.

## Polices et visuels

Inter et Gochi Hand sont distribuées sous licence SIL Open Font License (voir `src/fonts`). Les mascottes et l'icône appartiennent à ForgeMe.
