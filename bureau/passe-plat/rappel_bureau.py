"""Rappel du passe-plat (LiteLLM) vers le bureau des agents : socle technique, section 5.

Pour chaque appel de modèle, écrit une ligne JSON dans /evenements/litellm-AAAA-MM-JJ.jsonl
(date en temps universel) : le début de l'appel (l'agent réfléchit), puis sa fin (il répond)
ou une erreur. Le relais du bureau lit ces fichiers ; ils servent aussi à la rediffusion.

Règles :
- les extraits (question, réponse, erreur) sont tronqués à 80 caractères (ENF5) ;
- aucune clé, aucun en-tête, aucun texte complet n'est écrit ;
- ce module ne lève jamais d'exception : le bureau ne doit jamais gêner un appel.

Branché dans config.yaml : litellm_settings.callbacks: ["langfuse_otel", "rappel_bureau.bureau"],
le fichier étant monté à côté de la configuration, en /app/rappel_bureau.py.
"""
import datetime
import json
import os
import threading
import uuid

from litellm.integrations.custom_logger import CustomLogger

DOSSIER = os.environ.get("BUREAU_EVENEMENTS", "/evenements")
LONGUEUR = 80
USAGES = {"agent-de-code", "campagnes", "village"}
_verrou = threading.Lock()


def _extrait(texte):
    if not isinstance(texte, str):
        return ""
    texte = " ".join(texte.split())
    return texte if len(texte) <= LONGUEUR else texte[: LONGUEUR - 1] + "…"


def _texte(contenu):
    """Le texte d'un message, qu'il soit une chaîne ou une liste de parties."""
    if isinstance(contenu, str):
        return contenu
    if isinstance(contenu, list):
        return " ".join(p.get("text", "") for p in contenu if isinstance(p, dict) and p.get("type") == "text")
    return ""


def _question(messages):
    """La dernière question posée au modèle (dernier message de l'utilisateur)."""
    for m in reversed(messages or []):
        if isinstance(m, dict) and m.get("role") == "user":
            return _extrait(_texte(m.get("content")))
    return ""


def _usage(alias):
    return alias if alias in USAGES else "pilote"


def _meta_client(meta):
    """Métadonnées posées par le client dans la requête : agent, essai, graine."""
    meta = meta if isinstance(meta, dict) else {}
    return {k: str(meta[k])[:60] for k in ("agent", "essai", "graine", "journee", "scene") if meta.get(k) is not None}


def _ecrire(evenement):
    try:
        maintenant = datetime.datetime.now(datetime.timezone.utc)
        evenement = {"horodatage": maintenant.isoformat(timespec="milliseconds").replace("+00:00", "Z"), "source": "litellm", **evenement}
        ligne = json.dumps(evenement, ensure_ascii=False) + "\n"
        chemin = os.path.join(DOSSIER, f"litellm-{maintenant:%Y-%m-%d}.jsonl")
        with _verrou, open(chemin, "a", encoding="utf-8") as f:
            f.write(ligne)
    except Exception:
        pass


def _reponse(slo):
    """Extrait de la réponse, noms des outils demandés par le modèle, extrait du raisonnement."""
    try:
        reponse = slo.get("response") or {}
        message = (reponse.get("choices") or [{}])[0].get("message") or {}
        outils = [(t.get("function") or {}).get("name", "") for t in (message.get("tool_calls") or []) if isinstance(t, dict)]
        return _extrait(_texte(message.get("content"))), [o for o in outils if o][:5], _extrait(message.get("reasoning_content") or "")
    except Exception:
        return "", [], ""


class RappelBureau(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        try:
            if call_type in ("completion", "acompletion", "text_completion", "atext_completion"):
                alias = getattr(user_api_key_dict, "key_alias", None)
                # La requête n'est jamais modifiée : sans identifiant, le bureau apparie début et fin par poste et par modèle
                _ecrire({
                    "type": "debut", "etat": "reflechit", "id": data.get("litellm_call_id") or "local-" + uuid.uuid4().hex[:12],
                    "cle": alias, "usage": _usage(alias), "modele": data.get("model"),
                    "question": _question(data.get("messages")), **_meta_client(data.get("metadata")),
                })
        except Exception:
            pass
        return None

    def _fin(self, kwargs, start_time, end_time, erreur):
        try:
            slo = kwargs.get("standard_logging_object") or {}
            meta = slo.get("metadata") or {}
            alias = meta.get("user_api_key_alias")
            try:
                duree = round((end_time - start_time).total_seconds(), 2)
            except Exception:
                duree = None
            evenement = {
                "type": "erreur" if erreur else "fin", "etat": "erreur" if erreur else "parle",
                "id": kwargs.get("litellm_call_id") or slo.get("litellm_call_id") or slo.get("id"),
                "cle": alias, "usage": _usage(alias),
                "modele": slo.get("model_group") or kwargs.get("model"),
                "version_modele": ((slo.get("response") or {}).get("model") if not erreur else None) or slo.get("model"),
                "tokens_entree": slo.get("prompt_tokens") or 0, "tokens_sortie": slo.get("completion_tokens") or 0,
                "duree_s": duree, "cout_estime": slo.get("response_cost") or 0,
                **_meta_client(meta.get("requester_metadata")),
            }
            if erreur:
                info = slo.get("error_information") or {}
                evenement["code"] = str(info.get("error_code") or "")[:10]
                evenement["extrait"] = _extrait(info.get("error_class") or slo.get("error_str") or "erreur")
            else:
                evenement["extrait"], evenement["outils"], raisonnement = _reponse(slo)
                if raisonnement and not evenement["extrait"]:
                    evenement["raisonnement"] = raisonnement
            _ecrire(evenement)
        except Exception:
            pass

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        self._fin(kwargs, start_time, end_time, erreur=False)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        self._fin(kwargs, start_time, end_time, erreur=True)


bureau = RappelBureau()
