<script>
  let { product, onClose } = $props()
  const inCatalog = $derived(product.activo !== false)

  function handleOverlayClick(e) {
    if (e.target === e.currentTarget) onClose()
  }

  function handleOverlayKeydown(e) {
    if (e.key === 'Escape') onClose()
  }
</script>

<div
  class="overlay"
  onclick={handleOverlayClick}
  onkeydown={handleOverlayKeydown}
  role="dialog"
  aria-modal="true"
  tabindex="-1"
>
  <div class="modal" role="document">
    <div class="modal-header">
      <div class="header-text">
        <p class="label-small">Detalle del libro</p>
        <h2>{product.nombre}</h2>
      </div>
      <button class="close" onclick={onClose} aria-label="Cerrar">✕</button>
    </div>

    {#if product.imagen}
      <div class="img-wrap">
        <img src={`/uploads/${product.imagen}`} alt={`Portada de ${product.nombre}`} />
      </div>
    {/if}

    <div class="modal-body">
      <div class="rule"><span>◆</span></div>

      <dl class="details">
        <div class="detail-row">
          <dt>Precio</dt>
          <dd class="price">
            {Number(product.precio).toLocaleString('es-ES', { style: 'currency', currency: 'EUR' })}
          </dd>
        </div>
        <div class="detail-row">
          <dt>Estado</dt>
          <dd class:in={inCatalog} class:out={!inCatalog}>
            {inCatalog ? 'Disponible' : 'Descatalogado'}
          </dd>
        </div>
        <div class="detail-row">
          <dt>Referencia</dt>
          <dd class="ref">{product._id}</dd>
        </div>
      </dl>
    </div>
  </div>
</div>

<style>
  .overlay {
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

  .modal {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    width: 100%;
    max-width: 420px;
    overflow: hidden;
    animation: rise 0.2s ease;
    box-shadow: var(--shadow-lg);
  }

  .modal-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 1.25rem 1.5rem 1rem;
    border-bottom: 1px solid var(--border);
    gap: 1rem;
  }

  .label-small {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.3rem;
  }

  h2 {
    font-family: var(--display);
    font-size: 1.15rem;
    font-weight: 600;
    line-height: 1.3;
    color: var(--ink);
  }

  .close {
    background: none;
    border: none;
    color: var(--muted);
    font-size: 0.9rem;
    padding: 0.25rem;
    transition: color 0.15s;
    flex-shrink: 0;
    margin-top: 0.1rem;
  }
  .close:hover { color: var(--ink); }

  .img-wrap {
    width: 100%;
    height: 200px;
    overflow: hidden;
    border-bottom: 1px solid var(--border);
  }
  .img-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }

  .modal-body { padding: 1.25rem 1.5rem 1.5rem; }

  .rule {
    text-align: center;
    color: var(--border-dark);
    font-size: 0.7rem;
    letter-spacing: 0.3em;
    margin-bottom: 1.1rem;
  }

  .details { display: flex; flex-direction: column; gap: 0; }

  .detail-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 0.55rem 0;
    border-bottom: 1px solid var(--border);
  }
  .detail-row:last-child { border-bottom: none; }

  dt {
    font-family: var(--mono);
    font-size: 0.72rem;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--muted);
  }

  dd {
    font-family: var(--body);
    font-size: 0.9rem;
    color: var(--ink);
    font-style: italic;
  }

  dd.price {
    font-family: var(--mono);
    font-style: normal;
    font-weight: 700;
    font-size: 1rem;
    color: var(--burgundy);
    letter-spacing: -0.01em;
  }

  dd.in  { color: var(--success); }
  dd.out { color: var(--danger);  }

  dd.ref {
    font-family: var(--mono);
    font-size: 0.68rem;
    font-style: normal;
    color: var(--muted);
    letter-spacing: 0.03em;
  }

  @keyframes fade { from { opacity: 0 } to { opacity: 1 } }
  @keyframes rise { from { transform: translateY(14px); opacity: 0 } to { transform: translateY(0); opacity: 1 } }
</style>
