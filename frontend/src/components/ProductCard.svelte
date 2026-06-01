<script>
  import { auth } from '../lib/store.svelte.js'

  let { product, onView, onEdit, onDelete } = $props()

  const isAdmin  = $derived(auth.user?.role === 'admin')
  const inCatalog = $derived(product.activo !== false)
</script>

<article class="card" class:out={!inCatalog}>
  <!-- Cover image -->
  <button class="cover" onclick={() => onView(product)} aria-label={`Ver detalles de ${product.nombre}`} tabindex="0">
    {#if product.imagen}
      <img src={`/uploads/${product.imagen}`} alt={`Portada de ${product.nombre}`} />
    {:else}
      <div class="no-cover" aria-hidden="true">
        <div class="spine-lines">
          <span></span><span></span><span></span>
        </div>
        <p class="no-cover-title">{product.nombre}</p>
      </div>
    {/if}

    <span class="badge" class:in={inCatalog}>{inCatalog ? 'Disponible' : 'Descatalogado'}</span>
  </button>

  <!-- Info -->
  <div class="info">
    <button class="title-btn" onclick={() => onView(product)} tabindex="0">
      {product.nombre}
    </button>
    <p class="price">
      {Number(product.precio).toLocaleString('es-ES', { style: 'currency', currency: 'EUR' })}
    </p>
  </div>

  {#if isAdmin}
    <div class="actions">
      <button class="btn-edit" onclick={() => onEdit(product)}>Editar</button>
      <button class="btn-del"  onclick={() => onDelete(product._id)}>Retirar</button>
    </div>
  {/if}
</article>

<style>
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: box-shadow 0.2s, transform 0.2s;
  }

  .card:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-3px);
  }

  .card.out { opacity: 0.58; }

  /* Cover */
  .cover {
    position: relative;
    display: block;
    width: 100%;
    height: 190px;
    background: var(--surface2);
    border: none;
    padding: 0;
    cursor: pointer;
    overflow: hidden;
  }

  .cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.25s ease;
    display: block;
  }

  .card:hover .cover img { transform: scale(1.04); }

  /* Placeholder cover — looks like a book spine */
  .no-cover {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, #c4b49a 0%, #a8956e 50%, #b8a580 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    padding: 1rem;
  }

  .spine-lines {
    display: flex;
    flex-direction: column;
    gap: 5px;
    width: 40px;
    opacity: 0.45;
  }
  .spine-lines span {
    display: block;
    height: 2px;
    background: var(--ink);
    border-radius: 1px;
  }
  .spine-lines span:nth-child(2) { width: 70%; }
  .spine-lines span:nth-child(3) { width: 40%; }

  .no-cover-title {
    font-family: var(--display);
    font-size: 0.72rem;
    font-style: italic;
    color: var(--ink);
    text-align: center;
    opacity: 0.6;
    max-width: 120px;
    line-height: 1.3;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
  }

  /* Availability badge */
  .badge {
    position: absolute;
    top: 0.55rem;
    right: 0.55rem;
    font-family: var(--mono);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.2rem 0.5rem;
    border-radius: 2px;
    background: rgba(139, 32, 32, 0.18);
    color: var(--danger);
    backdrop-filter: blur(4px);
  }
  .badge.in {
    background: rgba(45, 90, 61, 0.18);
    color: var(--success);
  }

  /* Info section */
  .info {
    padding: 0.85rem 1rem 0.7rem;
    flex: 1;
    border-top: 1px solid var(--border);
  }

  .title-btn {
    background: none;
    border: none;
    padding: 0;
    font-family: var(--display);
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--ink);
    text-align: left;
    cursor: pointer;
    line-height: 1.3;
    margin-bottom: 0.35rem;
    width: 100%;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    transition: color 0.15s;
  }
  .title-btn:hover { color: var(--burgundy); }

  .price {
    font-family: var(--mono);
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--burgundy);
    letter-spacing: -0.01em;
  }

  /* Admin actions */
  .actions {
    display: flex;
    border-top: 1px solid var(--border);
  }

  .btn-edit, .btn-del {
    flex: 1;
    padding: 0.45rem;
    background: transparent;
    border: none;
    font-family: var(--body);
    font-size: 0.78rem;
    letter-spacing: 0.02em;
    transition: background 0.15s, color 0.15s;
  }

  .btn-edit {
    color: var(--muted);
    border-right: 1px solid var(--border);
  }
  .btn-edit:hover { background: var(--surface2); color: var(--ink); }

  .btn-del { color: var(--muted); }
  .btn-del:hover { background: rgba(139, 32, 32, 0.06); color: var(--danger); }
</style>
