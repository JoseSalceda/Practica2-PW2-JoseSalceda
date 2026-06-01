<script>
  import { auth, toastStore } from '../lib/store.svelte.js'
  import { productsApi } from '../services/api.js'
  import ProductCard from '../components/ProductCard.svelte'
  import ProductForm from '../components/ProductForm.svelte'
  import ProductModal from '../components/ProductModal.svelte'
  import ConfirmDialog from '../components/ConfirmDialog.svelte'
  import Spinner from '../components/Spinner.svelte'

  const isAdmin = $derived(auth.user?.role === 'admin')

  let products       = $state([])
  let loading        = $state(false)
  let searchQuery    = $state('')
  let filterActive   = $state('all')
  let showForm       = $state(false)
  let editingProduct = $state(null)
  let viewingProduct = $state(null)
  let deletingId     = $state(null)

  const filteredProducts = $derived(
    products.filter(p => {
      const matchSearch = !searchQuery || p.nombre.toLowerCase().includes(searchQuery.toLowerCase())
      const matchActive =
        filterActive === 'all' ||
        (filterActive === 'active'   && p.activo !== false) ||
        (filterActive === 'inactive' && p.activo === false)
      return matchSearch && matchActive
    })
  )

  const totalCount   = $derived(products.length)
  const displayCount = $derived(filteredProducts.length)

  $effect(() => { loadProducts() })

  async function loadProducts() {
    loading = true
    try { products = await productsApi.getAll() }
    catch { toastStore.add('error', 'Error al cargar el catálogo') }
    finally { loading = false }
  }

  async function handleSave(data) {
    try {
      if (editingProduct) {
        const updated = await productsApi.update(editingProduct._id, data)
        products = products.map(p => p._id === editingProduct._id ? updated : p)
        toastStore.add('success', 'Libro actualizado')
      } else {
        const created = await productsApi.create(data)
        products = [...products, created]
        toastStore.add('success', 'Libro añadido al catálogo')
      }
      closeForm()
    } catch (e) {
      toastStore.add('error', e.message || 'Error al guardar')
      throw e
    }
  }

  async function handleDelete() {
    try {
      await productsApi.delete(deletingId)
      products = products.filter(p => p._id !== deletingId)
      toastStore.add('success', 'Libro retirado del catálogo')
    } catch { toastStore.add('error', 'Error al retirar el libro') }
    finally  { deletingId = null }
  }

  function openCreate()  { editingProduct = null; showForm = true }
  function openEdit(p)   { editingProduct = p;    showForm = true }
  function closeForm()   { showForm = false; editingProduct = null }
  function handleFormOverlayClick(e) {
    if (e.target === e.currentTarget) closeForm()
  }
  function handleFormOverlayKeydown(e) {
    if (e.key === 'Escape') closeForm()
  }
</script>

<div class="page">
  <!-- Page header -->
  <header class="page-header">
    <div class="header-text">
      <p class="eyebrow">Gestión de fondo</p>
      <h1>Catálogo</h1>
      <p class="count">
        {displayCount === totalCount
          ? `${totalCount} título${totalCount !== 1 ? 's' : ''}`
          : `${displayCount} de ${totalCount} títulos`}
      </p>
    </div>
    {#if isAdmin}
      <button class="btn-add" onclick={openCreate}>
        + Añadir título
      </button>
    {/if}
  </header>

  <div class="rule-ornament">— ◆ —</div>

  <!-- Filters -->
  <div class="filters">
    <div class="search-wrap">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
      <input type="text" bind:value={searchQuery} placeholder="Buscar por título..." />
    </div>

    <div class="filter-tabs">
      {#each [['all','Todos'],['active','Disponibles'],['inactive','Descatalogados']] as [val, label]}
        <button class:active={filterActive === val} onclick={() => filterActive = val}>
          {label}
        </button>
      {/each}
    </div>
  </div>

  <!-- Grid / States -->
  {#if loading}
    <div class="center-state">
      <Spinner size={28} />
      <p>Consultando catálogo…</p>
    </div>
  {:else if filteredProducts.length === 0}
    <div class="center-state">
      <p class="empty-ornament">✦</p>
      <p class="empty-msg">No se encontraron títulos</p>
      {#if searchQuery || filterActive !== 'all'}
        <button class="btn-reset" onclick={() => { searchQuery = ''; filterActive = 'all' }}>
          Limpiar filtros
        </button>
      {/if}
    </div>
  {:else}
    <div class="grid">
      {#each filteredProducts as product (product._id)}
        <ProductCard
          {product}
          onView={(p) => viewingProduct = p}
          onEdit={openEdit}
          onDelete={(id) => deletingId = id}
        />
      {/each}
    </div>
  {/if}
</div>

<!-- Form modal -->
{#if showForm}
  <div
    class="modal-overlay"
    onclick={handleFormOverlayClick}
    onkeydown={handleFormOverlayKeydown}
    role="dialog"
    aria-modal="true"
    tabindex="-1"
  >
    <div class="modal-box" role="document">
      <div class="modal-header">
        <div>
          <p class="eyebrow-sm">{editingProduct ? 'Editar título' : 'Nuevo título'}</p>
          <h2>{editingProduct ? editingProduct.nombre : 'Añadir al catálogo'}</h2>
        </div>
        <button class="close" onclick={closeForm} aria-label="Cerrar">✕</button>
      </div>
      <div class="modal-body">
        <ProductForm product={editingProduct} onSave={handleSave} onCancel={closeForm} />
      </div>
    </div>
  </div>
{/if}

{#if viewingProduct}
  <ProductModal product={viewingProduct} onClose={() => viewingProduct = null} />
{/if}

{#if deletingId}
  <ConfirmDialog
    message="¿Retirar este título del catálogo? Esta acción no se puede deshacer."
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
    margin-bottom: 1.5rem;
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
    letter-spacing: 0.02em;
    white-space: nowrap;
    flex-shrink: 0;
    transition: background 0.15s;
    margin-bottom: 0.3rem;
  }
  .btn-add:hover { background: var(--burgundy-h); }

  /* Filters */
  .filters {
    display: flex;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
    align-items: center;
  }

  .search-wrap {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0 0.85rem;
    flex: 1;
    min-width: 180px;
    color: var(--muted);
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .search-wrap:focus-within {
    border-color: var(--burgundy);
    box-shadow: 0 0 0 2px rgba(123, 31, 46, 0.07);
  }

  .search-wrap input {
    background: transparent;
    border: none;
    flex: 1;
    padding: 0.58rem 0;
    font-size: 0.88rem;
    font-style: italic;
    color: var(--text);
  }
  .search-wrap input:focus { box-shadow: none; }
  .search-wrap input::placeholder { color: var(--muted); }

  .filter-tabs { display: flex; gap: 0.25rem; }

  .filter-tabs button {
    padding: 0.38rem 0.85rem;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.82rem;
    font-style: italic;
    transition: all 0.15s;
  }
  .filter-tabs button:hover { color: var(--ink); background: var(--surface); }
  .filter-tabs button.active {
    background: var(--surface);
    border-color: var(--burgundy);
    color: var(--burgundy);
  }

  /* Grid */
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(195px, 1fr));
    gap: 1.1rem;
  }

  /* States */
  .center-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.75rem;
    padding: 5rem 2rem;
    color: var(--muted);
    text-align: center;
  }

  .empty-ornament {
    font-size: 1.5rem;
    opacity: 0.3;
  }

  .empty-msg {
    font-family: var(--display);
    font-style: italic;
    font-size: 1rem;
  }

  .btn-reset {
    margin-top: 0.25rem;
    padding: 0.38rem 1rem;
    background: transparent;
    border: 1px solid var(--border-dark);
    color: var(--muted);
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.83rem;
    font-style: italic;
    transition: all 0.15s;
  }
  .btn-reset:hover { color: var(--ink); border-color: var(--ink); }

  /* Modal */
  .modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(28, 17, 10, 0.5);
    z-index: 200;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
    animation: fade 0.15s ease;
    backdrop-filter: blur(2px);
  }

  .modal-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--burgundy);
    border-radius: var(--radius-lg);
    width: 100%;
    max-width: 450px;
    animation: rise 0.2s ease;
    box-shadow: var(--shadow-lg);
  }

  .modal-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 1.2rem 1.5rem 1rem;
    border-bottom: 1px solid var(--border);
    gap: 1rem;
  }

  .eyebrow-sm {
    font-family: var(--mono);
    font-size: 0.63rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.25rem;
  }

  .modal-header h2 {
    font-family: var(--display);
    font-size: 1rem;
    font-weight: 600;
    font-style: italic;
    color: var(--ink);
    line-height: 1.3;
    max-width: 300px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .close {
    background: none;
    border: none;
    color: var(--muted);
    font-size: 0.85rem;
    padding: 0.2rem;
    transition: color 0.15s;
    flex-shrink: 0;
    margin-top: 0.15rem;
  }
  .close:hover { color: var(--ink); }

  .modal-body { padding: 1.5rem; }

  @keyframes fade { from { opacity: 0 } to { opacity: 1 } }
  @keyframes rise { from { transform: translateY(12px); opacity: 0 } to { transform: translateY(0); opacity: 1 } }

  @media (max-width: 640px) {
    .page-header { flex-direction: column; align-items: flex-start; }
    h1 { font-size: 1.7rem; }
    .grid { grid-template-columns: repeat(auto-fill, minmax(155px, 1fr)); }
    .filters { flex-direction: column; align-items: stretch; }
    .filter-tabs { justify-content: stretch; }
    .filter-tabs button { flex: 1; }
  }
</style>
