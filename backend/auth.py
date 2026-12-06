"""Replit OIDC + PKCE. Signed identity is verified only on the server.

Sessions/one-use login state live in PostgreSQL, not process memory. No local
passwords, auto-provisioning, role headers, or email-based account matching.
"""
import base64
import hashlib
import hmac
import os
import secrets
import time
from functools import lru_cache
from urllib.parse import urlencode

import httpx
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

from .db import database

router = APIRouter()
ISSUER = "https://replit.com/oidc"
COOKIE = "fixdesk_sid"


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


@lru_cache(maxsize=1)
def oidc_configuration():
    response = httpx.get(f"{ISSUER}/.well-known/openid-configuration", timeout=15)
    response.raise_for_status()
    config = response.json()
    if config["issuer"] != ISSUER:
        raise ValueError("Unexpected OIDC issuer")
    return config


@lru_cache(maxsize=1)
def jwks_client():
    return jwt.PyJWKClient(oidc_configuration()["jwks_uri"])


def verify_identity(token: str, nonce: str) -> dict:
    key = jwks_client().get_signing_key_from_jwt(token).key
    claims = jwt.decode(
        token, key, algorithms=["RS256", "PS256"],
        issuer=ISSUER, audience=os.environ["REPL_ID"],
        options={"require": ["exp", "iat", "sub", "iss", "aud", "nonce"]},
    )
    if not isinstance(claims["sub"], str) or not claims["sub"]:
        raise ValueError("Missing identity")
    if not hmac.compare_digest(claims["nonce"], nonce):
        raise ValueError("Invalid identity nonce")
    if ("azp" in claims and claims["azp"] != os.environ["REPL_ID"]) or (
        isinstance(claims["aud"], list) and len(claims["aud"]) > 1 and "azp" not in claims
    ):
        raise ValueError("Invalid authorized party")
    return claims


def public_origin(request: Request) -> str:
    # Proxy headers are accepted only from Replit's managed reverse proxy.
    # In local Docker use the explicit PUBLIC_ORIGIN, never a browser-sent ID.
    configured = os.environ.get("PUBLIC_ORIGIN")
    if configured:
        return configured.rstrip("/")
    host = request.headers.get("x-forwarded-host", request.headers.get("host", ""))
    allowed = set(filter(None, os.environ.get("REPLIT_DOMAINS", "").split(",")))
    allowed.add(os.environ.get("REPLIT_DEV_DOMAIN", ""))
    if host not in allowed:
        raise HTTPException(400, "Unrecognized application host")
    return f"https://{host}"


def secure_cookies() -> bool:
    return not os.environ.get("PUBLIC_ORIGIN", "").startswith("http://localhost")


def current_user(request: Request, db=database):
    sid = request.cookies.get(COOKIE)
    if not sid or len(sid) > 256:
        raise HTTPException(401, "Please log in")
    user = db.execute(
        """SELECT u.id, u.email, u.role, u.residence_id, u.room_id,
                  r.name AS residence_name, rm.label AS room_label, s.csrf_token
           FROM auth_sessions s JOIN users u ON u.id=s.user_id
           JOIN residences r ON r.id=u.residence_id
           LEFT JOIN rooms rm ON rm.id=u.room_id
           WHERE s.token_hash=%s AND s.expires_at > now()
             AND s.auth_subject=u.auth_subject""", (digest(sid),),
    ).fetchone()
    if not user:
        raise HTTPException(401, "Your session expired. Please log in again")
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        csrf = request.headers.get("x-csrf-token", "")
        if not hmac.compare_digest(csrf, user["csrf_token"]):
            raise HTTPException(403, "Invalid security token. Refresh and try again")
    return user


@router.get("/login")
def login(request: Request, db=database):
    if not os.environ.get("REPL_ID"):
        raise HTTPException(503, "Login requires this application's Replit identity")
    try:
        config = oidc_configuration()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(503, "Login provider is temporarily unavailable")
    state, nonce, verifier = (secrets.token_urlsafe(32) for _ in range(3))
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    callback = public_origin(request) + "/api/callback"
    db.execute("DELETE FROM oidc_flows WHERE expires_at < now()")
    db.execute(
        """INSERT INTO oidc_flows(state_hash, nonce, verifier, redirect_uri, expires_at)
           VALUES(%s,%s,%s,%s,now()+interval '10 minutes')""",
        (digest(state), nonce, verifier, callback),
    )
    params = dict(client_id=os.environ["REPL_ID"], response_type="code",
                  redirect_uri=callback, scope="openid email profile",
                  code_challenge=challenge, code_challenge_method="S256",
                  state=state, nonce=nonce, prompt="login consent")
    response = RedirectResponse(config["authorization_endpoint"] + "?" + urlencode(params), 302)
    previous = request.cookies.get(COOKIE)
    if previous:
        db.execute("DELETE FROM auth_sessions WHERE token_hash=%s", (digest(previous),))
    response.delete_cookie(COOKIE, path="/")
    response.set_cookie("fixdesk_oidc", state, httponly=True, secure=secure_cookies(),
                        samesite="lax", max_age=600, path="/api/callback")
    return response


@router.get("/callback")
def callback(request: Request, db=database):
    state = request.query_params.get("state", "")
    bound_state = request.cookies.get("fixdesk_oidc", "")
    if not state or not bound_state or not hmac.compare_digest(state, bound_state):
        raise HTTPException(400, "Invalid login state. Start login again")
    flow = db.execute(
        "DELETE FROM oidc_flows WHERE state_hash=%s AND expires_at>now() RETURNING *",
        (digest(state),),
    ).fetchone()
    # Return errors (rather than raising) after consuming state so this transaction
    # commits the deletion even when token verification fails. DELETE locks serialize replays.
    if not flow or not request.query_params.get("code"):
        return JSONResponse({"detail": "Login expired or was cancelled. Start again"}, status_code=400)
    try:
        config = oidc_configuration()
        tokens_response = httpx.post(
            config["token_endpoint"],
            data=dict(grant_type="authorization_code", client_id=os.environ["REPL_ID"],
                      code=request.query_params["code"], redirect_uri=flow["redirect_uri"],
                      code_verifier=flow["verifier"]), timeout=15,
        )
        tokens_response.raise_for_status()
        claims = verify_identity(tokens_response.json()["id_token"], flow["nonce"])
    except (httpx.HTTPError, jwt.PyJWTError, ValueError, KeyError, TypeError):
        return JSONResponse({"detail": "Identity verification failed. Please log in again"}, status_code=401)
    user = db.execute("SELECT id FROM users WHERE auth_subject=%s", (claims["sub"],)).fetchone()
    response = RedirectResponse("/", 303) if user else HTMLResponse(
        '<!doctype html><html lang="en"><meta name="viewport" content="width=device-width">'
        '<title>Access not provisioned · Fixdesk</title>'
        '<body style="font-family:system-ui;background:#f9f8f5;color:#183c2d;padding:2rem;max-width:36rem;margin:auto">'
        '<h1>Access not provisioned</h1><p>Your identity was verified, but no residence account is assigned to it. '
        'Ask your residence office to provision access, then log in again.</p>'
        '<a href="/?auth_error=not_provisioned">Back to Fixdesk</a></body></html>', status_code=403,
    )
    response.delete_cookie("fixdesk_oidc", path="/api/callback")
    if not user:
        response.delete_cookie(COOKIE, path="/")
        # Verified pending subjects are visible only to the database operator.
        db.execute(
            """INSERT INTO pending_identities(auth_subject) VALUES(%s)
               ON CONFLICT(auth_subject) DO UPDATE SET last_seen=now()""", (claims["sub"],),
        )
        return response
    sid, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    ttl = min(8 * 3600, max(0, int(claims["exp"]) - int(time.time())))
    if not ttl:
        return JSONResponse({"detail": "Identity expired"}, status_code=401)
    db.execute("DELETE FROM auth_sessions WHERE expires_at < now()")
    db.execute(
        """INSERT INTO auth_sessions(token_hash,user_id,auth_subject,csrf_token,expires_at)
           VALUES(%s,%s,%s,%s,now()+(%s * interval '1 second'))""",
        (digest(sid), user["id"], claims["sub"], csrf, ttl),
    )
    db.execute(
        "INSERT INTO events(user_id,residence_id,name) SELECT id,residence_id,'login' FROM users WHERE id=%s",
        (user["id"],),
    )
    response.set_cookie(COOKIE, sid, httponly=True, secure=secure_cookies(),
                        samesite="lax", path="/", max_age=ttl)
    response.headers["Cache-Control"] = "no-store"
    return response


@router.post("/logout")
def logout(request: Request, db=database):
    # Permit unmapped/expired accounts to clear cookies; a valid session still requires CSRF.
    sid = request.cookies.get(COOKIE)
    if sid:
        session = db.execute("SELECT csrf_token FROM auth_sessions WHERE token_hash=%s", (digest(sid),)).fetchone()
        if session and not hmac.compare_digest(request.headers.get("x-csrf-token", ""), session["csrf_token"]):
            raise HTTPException(403, "Invalid security token")
        db.execute("DELETE FROM auth_sessions WHERE token_hash=%s", (digest(sid),))
    response = JSONResponse({"success": True})
    response.delete_cookie(COOKIE, path="/")
    response.headers["Clear-Site-Data"] = '"cache", "storage"'
    response.headers["Cache-Control"] = "no-store"
    return response
