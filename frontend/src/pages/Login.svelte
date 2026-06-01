<script>
  import { auth, toastStore } from '../lib/store.svelte.js'
  import { authApi } from '../services/api.js'
  import Spinner from '../components/Spinner.svelte'

  let username = $state('')
  let password = $state('')
  let loading  = $state(false)
  let error    = $state('')

  function decodeToken(token) {
    try { return JSON.parse(atob(token.split('.')[1])) }
    catch { return {} }
  }

  async function handleLogin() {
    if (!username.trim() || !password) { error = 'Completa todos los campos'; return }
    loading = true; error = ''
    try {
      const res = await authApi.login(username.trim(), password)
      const user = decodeToken(res.token)
      auth.login(res.token, user)
      toastStore.add('success', `Bienvenido, ${user.username}.`)
    } catch (e) {
      error = e.message || 'Credenciales incorrectas'
    } finally {
      loading = false
    }
  }
</script>

<div class="wrap">
  <div class="page-split">

    <!-- Left decorative panel -->
    <div class="deco" aria-hidden="true">
      <div class="deco-inner">
        <p class="deco-label">est. 2025</p>
        <h1 class="deco-title">Folio</h1>
        <p class="deco-sub">librería</p>
        <div class="deco-rule">— ◆ —</div>
        <blockquote>
          "Una habitación sin libros es como un cuerpo sin alma."
          <cite>— Cicerón</cite>
        </blockquote>
      </div>
      <div class="deco-stripes" aria-hidden="true">
        {#each Array(12) as _}
          <div class="stripe"></div>
        {/each}
      </div>
    </div>

    <!-- Right form panel -->
    <div class="form-panel">
      <div class="form-wrap">
        <div class="form-header">
          <p class="eyebrow">Acceso al sistema</p>
          <h2>Iniciar sesión</h2>
        </div>

        <form onsubmit={(e) => { e.preventDefault(); handleLogin() }}>
          {#if error}
            <div class="alert" role="alert">{error}</div>
          {/if}

          <div class="field">
            <label for="l-user">Usuario</label>
            <input id="l-user" type="text" bind:value={username}
              placeholder="nombre de usuario" autocomplete="username" />
          </div>

          <div class="field">
            <label for="l-pass">Contraseña</label>
            <input id="l-pass" type="password" bind:value={password}
              placeholder="••••••••" autocomplete="current-password" />
          </div>

          <button type="submit" class="btn-login" disabled={loading}>
            {#if loading}
              <Spinner size={16} />
              Verificando...
            {:else}
              Entrar
            {/if}
          </button>
        </form>
      </div>
    </div>

  </div>
</div>

<style>
  .wrap {
    min-height: 100vh;
    display: flex;
    align-items: stretch;
  }

  .page-split {
    display: flex;
    width: 100%;
  }

  /* Decorative left column */
  .deco {
    flex: 0 0 42%;
    background: var(--burgundy);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 3rem 2.5rem;
    position: relative;
    overflow: hidden;
  }

  .deco-inner {
    position: relative;
    z-index: 1;
    text-align: center;
    color: #faf6ee;
  }

  .deco-label {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    opacity: 0.55;
    margin-bottom: 1rem;
  }

  .deco-title {
    font-family: var(--display);
    font-size: clamp(3rem, 6vw, 5.5rem);
    font-weight: 700;
    line-height: 1;
    letter-spacing: -0.02em;
    color: #faf6ee;
  }

  .deco-sub {
    font-family: var(--body);
    font-size: 1rem;
    font-style: italic;
    opacity: 0.65;
    margin-top: 0.3rem;
    margin-bottom: 1.5rem;
  }

  .deco-rule {
    font-size: 0.65rem;
    letter-spacing: 0.3em;
    opacity: 0.4;
    margin-bottom: 1.75rem;
  }

  blockquote {
    font-family: var(--body);
    font-size: 0.85rem;
    font-style: italic;
    line-height: 1.6;
    opacity: 0.7;
    max-width: 240px;
    margin: 0 auto;
  }

  cite {
    display: block;
    font-style: normal;
    font-family: var(--mono);
    font-size: 0.68rem;
    letter-spacing: 0.05em;
    margin-top: 0.6rem;
    opacity: 0.8;
  }

  /* Background pattern */
  .deco-stripes {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    pointer-events: none;
  }

  .stripe {
    flex: 1;
    border-bottom: 1px solid rgba(250, 246, 238, 0.04);
  }

  /* Right form column */
  .form-panel {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 3rem 2rem;
    background: var(--bg);
  }

  .form-wrap {
    width: 100%;
    max-width: 360px;
  }

  .form-header {
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border);
  }

  .eyebrow {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.5rem;
  }

  h2 {
    font-family: var(--display);
    font-size: 1.7rem;
    font-weight: 600;
    font-style: italic;
    color: var(--ink);
  }

  form { display: flex; flex-direction: column; gap: 1.1rem; }

  .field { display: flex; flex-direction: column; gap: 0.35rem; }

  label {
    font-family: var(--mono);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
  }

  input { width: 100%; }

  .alert {
    background: rgba(139, 32, 32, 0.07);
    border: 1px solid rgba(139, 32, 32, 0.25);
    border-left: 3px solid var(--danger);
    color: var(--danger);
    padding: 0.65rem 0.85rem;
    border-radius: var(--radius);
    font-size: 0.87rem;
    font-style: italic;
  }

  .btn-login {
    margin-top: 0.5rem;
    padding: 0.75rem;
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.95rem;
    font-style: italic;
    letter-spacing: 0.03em;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    transition: background 0.15s;
  }
  .btn-login:hover:not(:disabled) { background: var(--burgundy-h); }
  .btn-login:disabled { opacity: 0.6; cursor: not-allowed; }

  @media (max-width: 700px) {
    .page-split { flex-direction: column; }
    .deco { flex: 0 0 auto; padding: 2.5rem 1.5rem; min-height: 220px; }
    .deco-title { font-size: 3rem; }
    blockquote { display: none; }
    .form-panel { padding: 2rem 1.25rem; }
  }
</style>
