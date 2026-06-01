<script>
  import { auth, toastStore } from '../lib/store.svelte.js'
  import { usersApi } from '../services/api.js'
  import Spinner from '../components/Spinner.svelte'

  let editMode    = $state(false)
  let newUsername = $state(auth.user?.username ?? '')
  let newPassword = $state('')
  let loading     = $state(false)

  const isAdmin  = $derived(auth.user?.role === 'admin')
  const initial  = $derived((auth.user?.username?.[0] ?? '?').toUpperCase())

  async function handleSave() {
    if (!newUsername.trim()) { toastStore.add('error', 'El nombre no puede estar vacío'); return }
    loading = true
    try {
      const data = { username: newUsername.trim() }
      if (newPassword) data.password = newPassword
      await usersApi.update(auth.user.id, data)
      auth.login(auth.token, { ...auth.user, username: newUsername.trim() })
      toastStore.add('success', 'Cuenta actualizada')
      editMode = false; newPassword = ''
    } catch (e) {
      toastStore.add('error', e.message || 'Error al actualizar')
    } finally { loading = false }
  }

  function cancel() {
    newUsername = auth.user?.username ?? ''
    newPassword = ''; editMode = false
  }
</script>

<div class="page">
  <header class="page-header">
    <p class="eyebrow">Cuenta de usuario</p>
    <h1>Mi cuenta</h1>
  </header>

  <div class="rule-ornament">— ◆ —</div>

  <div class="card">
    <!-- Avatar -->
    <div class="avatar-wrap">
      <div class="avatar">{initial}</div>
      <span class="role-tag" class:admin={isAdmin}>{auth.user?.role}</span>
    </div>

    {#if !editMode}
      <div class="info-block">
        <p class="info-label">Nombre de usuario</p>
        <p class="info-value">{auth.user?.username}</p>
      </div>
      <div class="info-block">
        <p class="info-label">Rol en el sistema</p>
        <p class="info-value">{isAdmin ? 'Administrador' : 'Lector'}</p>
      </div>

      <div class="btns">
        <button class="btn-secondary" onclick={() => editMode = true}>Editar cuenta</button>
        <button class="btn-danger" onclick={() => { auth.logout(); location.hash = 'login' }}>
          Cerrar sesión
        </button>
      </div>

    {:else}
      <form onsubmit={(e) => { e.preventDefault(); handleSave() }}>
        <div class="field">
          <label for="p-uname">Nombre de usuario</label>
          <input id="p-uname" type="text" bind:value={newUsername} />
        </div>
        <div class="field">
          <label for="p-pwd">Nueva contraseña <span class="opt">— dejar vacío para no cambiar</span></label>
          <input id="p-pwd" type="password" bind:value={newPassword} placeholder="••••••••" autocomplete="new-password" />
        </div>
        <div class="btns">
          <button type="button" class="btn-secondary" onclick={cancel} disabled={loading}>Cancelar</button>
          <button type="submit" class="btn-primary" disabled={loading}>
            {#if loading}<Spinner size={14} />{/if}
            Guardar
          </button>
        </div>
      </form>
    {/if}
  </div>
</div>

<style>
  .page { max-width: 440px; padding-bottom: 3rem; }

  .eyebrow {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.25rem;
  }

  h1 {
    font-family: var(--display);
    font-size: 2.1rem;
    font-weight: 700;
    font-style: italic;
    color: var(--ink);
    line-height: 1;
    margin-bottom: 0.3rem;
  }

  .rule-ornament {
    font-size: 0.65rem;
    letter-spacing: 0.3em;
    color: var(--border-dark);
    margin-bottom: 1.75rem;
  }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--burgundy);
    border-radius: var(--radius-lg);
    padding: 2rem;
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
  }

  .avatar-wrap {
    display: flex;
    align-items: center;
    gap: 1rem;
  }

  .avatar {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: var(--burgundy);
    color: #faf6ee;
    font-family: var(--display);
    font-size: 1.4rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .role-tag {
    font-family: var(--mono);
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.25rem 0.65rem;
    border-radius: 2px;
    border: 1px solid var(--border-dark);
    color: var(--muted);
  }
  .role-tag.admin { border-color: var(--burgundy); color: var(--burgundy); }

  .info-block {
    padding: 0.6rem 0;
    border-bottom: 1px solid var(--border);
  }
  .info-block:last-of-type { border-bottom: none; }

  .info-label {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.25rem;
  }

  .info-value {
    font-family: var(--display);
    font-size: 1rem;
    font-style: italic;
    color: var(--ink);
  }

  form { display: flex; flex-direction: column; gap: 1rem; }

  .field { display: flex; flex-direction: column; gap: 0.35rem; }

  label {
    font-family: var(--mono);
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
  }

  .opt {
    font-family: var(--body);
    font-style: italic;
    font-weight: 400;
    text-transform: none;
    letter-spacing: 0;
    font-size: 0.75rem;
  }

  input { width: 100%; }

  .btns { display: flex; gap: 0.75rem; }

  .btn-primary, .btn-secondary, .btn-danger {
    flex: 1;
    padding: 0.6rem;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    font-style: italic;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    transition: all 0.15s;
  }

  .btn-primary {
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
  }
  .btn-primary:hover:not(:disabled) { background: var(--burgundy-h); }

  .btn-secondary {
    background: transparent;
    border: 1px solid var(--border-dark);
    color: var(--muted);
  }
  .btn-secondary:hover:not(:disabled) { border-color: var(--ink); color: var(--ink); }

  .btn-danger {
    background: transparent;
    border: 1px solid rgba(139, 32, 32, 0.3);
    color: var(--danger);
  }
  .btn-danger:hover { background: rgba(139, 32, 32, 0.06); border-color: var(--danger); }

  button:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
