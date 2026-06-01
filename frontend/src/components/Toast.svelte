<script>
  import { toastStore } from '../lib/store.svelte.js'
</script>

<div class="toast-container">
  {#each toastStore.list as toast (toast.id)}
    <div class="toast {toast.type}" role="alert">
      <span>{toast.message}</span>
      <button onclick={() => toastStore.remove(toast.id)} aria-label="Cerrar">×</button>
    </div>
  {/each}
</div>

<style>
  .toast-container {
    position: fixed;
    bottom: 1.5rem;
    right: 1.5rem;
    z-index: 1000;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    pointer-events: none;
  }

  .toast {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.7rem 1rem;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.87rem;
    min-width: 240px;
    max-width: 360px;
    box-shadow: var(--shadow-lg);
    animation: slideIn 0.2s ease;
    border-left: 3px solid transparent;
    background: var(--surface);
    pointer-events: auto;
    border: 1px solid var(--border);
    border-left-width: 3px;
  }

  .toast.success { border-left-color: var(--success); }
  .toast.error   { border-left-color: var(--danger);  }
  .toast.info    { border-left-color: var(--burgundy); }

  .toast span { flex: 1; color: var(--text); }

  .toast button {
    background: none;
    border: none;
    color: var(--muted);
    font-size: 1.15rem;
    line-height: 1;
    padding: 0;
    width: 18px;
    transition: color 0.15s;
    font-family: var(--body);
  }
  .toast button:hover { color: var(--text); }

  @keyframes slideIn {
    from { transform: translateX(110%); opacity: 0; }
    to   { transform: translateX(0);    opacity: 1; }
  }
</style>
