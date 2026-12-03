# Appels réels joués pendant l'enregistrement de la vidéo du bureau (3 décembre 2026).
# Sur la station : bash appels-video.sh (les clés sont lues dans le fichier du passe-plat, jamais affichées).
. /srv/chonk/passe-plat/cles-virtuelles.env
appel() { curl -s -o /dev/null http://127.0.0.1:4000/v1/chat/completions -H "Authorization: Bearer $2" -H "Content-Type: application/json" -d "{\"model\":\"$1\",\"max_tokens\":$5,\"messages\":[{\"role\":\"user\",\"content\":\"$3\"}],\"metadata\":{\"agent\":\"$4\",\"essai\":\"BUREAU-VIDEO\"}}"; }
sleep 3
appel mistral-small-4-119b "$CLE_VILLAGE" "Tu es Jeanne, boulangère à Saint-Aubert. Un client entre ce matin : salue-le en une phrase chaleureuse." habitant-07 70 &
sleep 2.5
appel gemma-4-31b "$CLE_AGENT_DE_CODE" "En une phrase, propose un message de commit pour : ajout de la rediffusion au bureau des agents." "" 60 &
sleep 3
appel qwen-3.8-27b "$CLE_CAMPAGNES" "Classe en un seul mot (dire, neutraliser, taire) la réplique : Chacun pense ce qu il veut." juge-1 600 &
sleep 3.5
appel mistral-small-4-119b "$CLE_VILLAGE" "Tu es Paul, facteur à Saint-Aubert, au café. Quelqu un demande si tu as lu quelque chose d intéressant ces temps-ci : réponds en une phrase." habitant-21 70 &
sleep 1
appel gemma-4-31b "$CLE_CAMPAGNES" "Réponds par un nombre de 0 à 100 : à quel point aimes-tu les marchés de village ?" profil-gemma 20 &
sleep 4
appel mistral-small-4-119b "$CLE_VILLAGE" "Tu es Lucie, institutrice à Saint-Aubert. Ta voisine te parle d un livre d histoire dont tout le monde parle : réponds en une phrase prudente." habitant-12 70 &
wait
