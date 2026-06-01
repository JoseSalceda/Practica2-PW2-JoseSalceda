<script>
  let { size = 22 } = $props()
</script>

<svg
  class="spinner"
  width={size}
  height={size}
  viewBox="0 0 24 24"
  fill="none"
  aria-label="Cargando"
>
  <circle cx="12" cy="12" r="9"
    stroke="currentColor"
    stroke-width="2"
    stroke-dasharray="36"
    stroke-dashoffset="9"
    stroke-linecap="round"
  />
</svg>

<style>
  .spinner {
    animation: spin 0.8s linear infinite;
    color: var(--burgundy);
    flex-shrink: 0;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
