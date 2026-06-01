<script>
  import { auth, toastStore } from '../lib/store.svelte.js'
  import { usersApi } from '../services/api.js'
  import ConfirmDialog from '../components/ConfirmDialog.svelte'
  import Spinner from '../components/Spinner.svelte'

  let users       = $state([])
  let loading     = $state(false)
  let deletingId  = $state(null)
  let showNewForm = $state(false)
  let saving      = $state(false)

  let newUsername = $state('')
  let newPassword = $state('')
  let newRole     = $state('user')

  const totalUsers = $derived(users.length)
  const adminCount = $derived(users.filter(u => u.role === 'admin').length)

  $effect(() => { loadUsers() })

  async function loadUsers() {
    loading = true
    try   { users = await usersApi.getAll() }
    catch { toastStore.add('error', 'Error al cargar usuarios') }
    finally { loading = false }
  }

  async function handleRoleChange(user, role) {
    try {
      await usersApi.update(user._id, { role })
      users = users.map(u => u._id === user._id ? { ...u, role } : u)
      toastStore.add('success', `Rol cambiado a "${role}"`)
    } catch { toastStore.add('error', 'Error al cambiar el rol') }
  }

  async function handleDelete() {
    try {
      await usersApi.delete(deletingId)
      users = users.filter(u => u._id !== deletingId)
      toastStore.add('success', 'Usuario eliminado')
    } catch { toastStore.add('error', 'Error al eliminar') }
    finally   { deletingId = null }
  }

  async function handleCreate(e) {
    e.preventDefault()
    if (!newUsername.trim() || !newPassword) { toastStore.add('error', 'Rellena todos los campos'); return }
    saving = true
    try {
      const user = await usersApi.create({ username: newUsername.trim(), password: newPassword, role: newRole })
      users = [...users, user]
      toastStore.add('success', `Usuario "${user.username}" creado`)
      newUsername = ''; newPassword = ''; newRole = 'user'; showNewForm = false
    } catch (e) { toastStore.add('error', e.message || 'Error al crear') }
    finally { saving = false }
  }

  const isSelf = (u) => u._id === auth.user?.id || u.id === auth.user?.id
</script>

<div class="page">
  <header class="page-header">
    <div>
      <p class="eyebrow">Panel de administración</p>
      <h1>Gestión</h1>
      <p class="count">
        {totalUsers} usuario{totalUsers !== 1 ? 's' : ''} &middot;
        {adminCount} admin{adminCount !== 1 ? 's' : ''}
      </p>
    </div>
    <button class="btn-add" onclick={() => showNewForm = !showNewForm}>
      {showNewForm ? '— Cancelar' : '+ Nuevo usuario'}
    </button>
  </header>

  <div class="rule-ornament">— ◆ —</div>

  {#if showNewForm}
    <div class="new-form-card">
      <p class="form-title">Registrar nuevo usuario</p>
      <form onsubmit={handleCreate}>
        <div class="form-row">
          <div class="field">
            <label for="nu-u">Usuario</label>
            <input id="nu-u" type="text" bind:value={newUsername} placeholder="nombre" />
          </div>
          <div class="field">
            <label for="nu-p">Contraseña</label>
            <input id="nu-p" type="password" bind:value={newPassword} placeholder="contraseña" />
          </div>
          <div class="field field-sm">
            <label for="nu-r">Rol</label>
            <select id="nu-r" bind:value={newRole}>
              <option value="user">lector</option>
              <option value="admin">admin</option>
            </select>
          </div>
          <button type="submit" class="btn-create" disabled={saving}>
            {#if saving}<Spinner size={14} />{:else}Crear{/if}
          </button>
        </div>
      </form>
    </div>
  {/if}

  {#if loading}
    <div class="center-state"><Spinner size={28} /></div>
  {:else}
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Usuario</th>
            <th>Rol</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          {#each users as user (user._id)}
            <tr class:self={isSelf(user)}>
              <td>
                <span class="uname">{user.username}</span>
                {#if isSelf(user)}<span class="you-badge">tú</span>{/if}
              </td>
              <td>
                <select
                  value={user.role}
                  onchange={(e) => handleRoleChange(user, e.target.value)}
                  disabled={isSelf(user)}
                  class="role-select"
                  class:is-admin={user.role === 'admin'}
                >
                  <option value="user">lector</option>
                  <option value="admin">admin</option>
                </select>
              </td>
              <td>
                <button class="btn-del" onclick={() => deletingId = user._id} disabled={isSelf(user)}>
                  Eliminar
                </button>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</div>

{#if deletingId}
  <ConfirmDialog
    message="¿Eliminar este usuario? Esta acción no se puede deshacer."
    onConfirm={handleDelete}
    onCancel={() => deletingId = null}
  />
{/if}

<style>
  .page { padding-bottom: 3rem; }

  .page-header {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 0.75rem;
  }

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

  .count {
    font-family: var(--body);
    font-size: 0.85rem;
    color: var(--muted);
    font-style: italic;
  }

  .rule-ornament {
    font-size: 0.65rem;
    letter-spacing: 0.3em;
    color: var(--border-dark);
    margin-bottom: 1.75rem;
  }

  .btn-add {
    padding: 0.55rem 1.1rem;
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    font-style: italic;
    white-space: nowrap;
    flex-shrink: 0;
    transition: background 0.15s;
    margin-bottom: 0.3rem;
  }
  .btn-add:hover { background: var(--burgundy-h); }

  /* New user form */
  .new-form-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 2px solid var(--burgundy);
    border-radius: var(--radius-lg);
    padding: 1.25rem 1.5rem;
    margin-bottom: 1.5rem;
  }

  .form-title {
    font-family: var(--display);
    font-size: 0.88rem;
    font-style: italic;
    color: var(--muted);
    margin-bottom: 0.85rem;
  }

  .form-row {
    display: flex;
    gap: 0.75rem;
    align-items: flex-end;
    flex-wrap: wrap;
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
    flex: 1;
    min-width: 130px;
  }
  .field-sm { flex: 0 0 100px; min-width: 90px; }

  label {
    font-family: var(--mono);
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
  }

  input, select { width: 100%; }

  .btn-create {
    padding: 0.55rem 1.1rem;
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    font-style: italic;
    white-space: nowrap;
    align-self: flex-end;
    display: flex;
    align-items: center;
    gap: 0.4rem;
    transition: background 0.15s;
  }
  .btn-create:hover:not(:disabled) { background: var(--burgundy-h); }
  .btn-create:disabled { opacity: 0.5; cursor: not-allowed; }

  /* Table */
  .table-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    overflow: hidden;
    overflow-x: auto;
    box-shadow: var(--shadow);
  }

  table { width: 100%; border-collapse: collapse; min-width: 380px; }

  thead th {
    padding: 0.75rem 1.25rem;
    text-align: left;
    font-family: var(--mono);
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    background: var(--surface2);
    border-bottom: 1px solid var(--border);
  }

  tbody tr {
    border-bottom: 1px solid var(--border);
    transition: background 0.1s;
  }
  tbody tr:last-child { border-bottom: none; }
  tbody tr:hover { background: var(--surface2); }
  tbody tr.self { background: rgba(123, 31, 46, 0.03); }

  tbody td { padding: 0.8rem 1.25rem; vertical-align: middle; }

  .uname {
    font-family: var(--display);
    font-size: 0.9rem;
    font-style: italic;
    color: var(--ink);
  }

  .you-badge {
    font-family: var(--mono);
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.15rem 0.4rem;
    border-radius: 2px;
    border: 1px solid var(--burgundy);
    color: var(--burgundy);
    margin-left: 0.4rem;
    vertical-align: middle;
  }

  .role-select {
    width: auto;
    padding: 0.28rem 0.55rem;
    font-size: 0.83rem;
    font-style: italic;
  }
  .role-select.is-admin { color: var(--burgundy); border-color: rgba(123, 31, 46, 0.35); }

  .btn-del {
    padding: 0.3rem 0.75rem;
    background: transparent;
    border: 1px solid rgba(139, 32, 32, 0.2);
    color: var(--danger);
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.8rem;
    font-style: italic;
    transition: all 0.15s;
  }
  .btn-del:hover:not(:disabled) { background: rgba(139, 32, 32, 0.06); border-color: var(--danger); }
  .btn-del:disabled { opacity: 0.3; cursor: not-allowed; }

  .center-state { display: flex; justify-content: center; padding: 3rem; }

  @media (max-width: 640px) {
    .page-header { flex-direction: column; align-items: flex-start; }
    h1 { font-size: 1.7rem; }
    .form-row { flex-direction: column; }
    .field, .field-sm { min-width: unset; flex: unset; width: 100%; }
    .btn-create { width: 100%; justify-content: center; }
  }
</style>
