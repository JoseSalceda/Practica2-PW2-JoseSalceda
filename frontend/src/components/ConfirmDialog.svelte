<script>
  let { message = '¿Estás seguro?', onConfirm, onCancel } = $props()

  function handleOverlayClick(e) {
    if (e.target === e.currentTarget) onCancel()
  }

  function handleOverlayKeydown(e) {
    if (e.key === 'Escape') onCancel()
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
  <div class="dialog" role="document">
    <p class="eyebrow">Confirmar acción</p>
    <p class="message">{message}</p>
    <div class="rule">— ◆ —</div>
    <div class="actions">
      <button class="btn-cancel" onclick={onCancel}>Cancelar</button>
      <button class="btn-confirm" onclick={onConfirm}>Confirmar</button>
    </div>
  </div>
</div>

<style>
  .overlay {
    position: fixed;
    inset: 0;
    background: rgba(28, 17, 10, 0.5);
    z-index: 300;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
    animation: fade 0.15s ease;
    backdrop-filter: blur(2px);
  }

  .dialog {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--burgundy);
    border-radius: var(--radius-lg);
    padding: 2rem 2rem 1.75rem;
    width: 100%;
    max-width: 340px;
    text-align: center;
    animation: rise 0.2s ease;
    box-shadow: var(--shadow-lg);
  }

  .eyebrow {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.75rem;
  }

  .message {
    font-family: var(--display);
    font-size: 1rem;
    font-style: italic;
    line-height: 1.5;
    color: var(--ink);
    margin-bottom: 1.25rem;
  }

  .rule {
    font-size: 0.65rem;
    letter-spacing: 0.25em;
    color: var(--border-dark);
    margin-bottom: 1.5rem;
  }

  .actions { display: flex; gap: 0.75rem; }

  .btn-cancel, .btn-confirm {
    flex: 1;
    padding: 0.6rem;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    transition: all 0.15s;
  }

  .btn-cancel {
    background: transparent;
    border: 1px solid var(--border-dark);
    color: var(--muted);
  }
  .btn-cancel:hover { border-color: var(--ink); color: var(--ink); }

  .btn-confirm {
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
    font-style: italic;
  }
  .btn-confirm:hover { background: var(--burgundy-h); }

  @keyframes fade { from { opacity: 0 } to { opacity: 1 } }
  @keyframes rise { from { transform: translateY(12px); opacity: 0 } to { transform: translateY(0); opacity: 1 } }
</style>
