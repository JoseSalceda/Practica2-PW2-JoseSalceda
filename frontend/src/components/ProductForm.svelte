<script>
  import Spinner from './Spinner.svelte'

  let { product = null, onSave, onCancel } = $props()

  let titulo  = $state('')
  let precio  = $state('')
  let activo  = $state(true)
  let imagen  = $state(null)
  let loading = $state(false)
  let errors  = $state({})
  let productKey = $state(undefined)

  $effect(() => {
    const nextProductKey = product?._id ?? null
    if (productKey !== nextProductKey) {
      titulo = product?.nombre ?? ''
      precio = product?.precio ?? ''
      activo = product?.activo !== false
      imagen = null
      errors = {}
      productKey = nextProductKey
    }
  })

  function validate() {
    const e = {}
    if (!titulo.trim()) e.titulo = 'El título es obligatorio'
    if (precio === '' || isNaN(precio) || Number(precio) < 0) e.precio = 'Introduce un precio válido'
    return e
  }

  async function handleSubmit() {
    errors = validate()
    if (Object.keys(errors).length > 0) return
    loading = true
    try {
      let data
      if (product) {
        data = { nombre: titulo, precio: Number(precio), activo }
      } else {
        data = new FormData()
        data.append('nombre', titulo)
        data.append('precio', Number(precio))
        data.append('activo', activo)
        if (imagen) data.append('imagen', imagen)
      }
      await onSave(data)
    } finally {
      loading = false
    }
  }
</script>

<form onsubmit={(e) => { e.preventDefault(); handleSubmit() }}>
  <div class="field">
    <label for="f-titulo">Título <span class="req">*</span></label>
    <input id="f-titulo" type="text" bind:value={titulo}
      placeholder="Título del libro" class:invalid={errors.titulo} />
    {#if errors.titulo}<p class="err">{errors.titulo}</p>{/if}
  </div>

  <div class="field">
    <label for="f-precio">Precio (€) <span class="req">*</span></label>
    <input id="f-precio" type="number" step="0.01" min="0" bind:value={precio}
      placeholder="0,00" class:invalid={errors.precio} />
    {#if errors.precio}<p class="err">{errors.precio}</p>{/if}
  </div>

  <div class="field">
    <label class="check-label">
      <input type="checkbox" bind:checked={activo} />
      <span>Disponible en catálogo</span>
    </label>
  </div>

  {#if !product}
    <div class="field">
      <label for="f-portada">Portada <span class="opt">(opcional)</span></label>
      <input id="f-portada" type="file" accept="image/*"
        onchange={(e) => imagen = e.target.files[0] || null} />
    </div>
  {/if}

  <div class="form-actions">
    <button type="button" class="btn-cancel" onclick={onCancel} disabled={loading}>
      Cancelar
    </button>
    <button type="submit" class="btn-save" disabled={loading}>
      {#if loading}<Spinner size={15} />{/if}
      {product ? 'Guardar cambios' : 'Añadir al catálogo'}
    </button>
  </div>
</form>

<style>
  form { display: flex; flex-direction: column; gap: 1.1rem; }

  .field { display: flex; flex-direction: column; gap: 0.35rem; }

  label {
    font-family: var(--mono);
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--muted);
  }

  .req { color: var(--burgundy); font-style: normal; }
  .opt { font-weight: 400; text-transform: none; letter-spacing: 0; font-family: var(--body); font-style: italic; font-size: 0.78rem; }

  input { width: 100%; }

  input[type='file'] {
    background: transparent;
    border: 1px dashed var(--border-dark);
    padding: 0.75rem;
    font-style: italic;
    color: var(--muted);
  }

  input.invalid { border-color: var(--danger) !important; box-shadow: 0 0 0 2px rgba(139,32,32,0.08); }

  .err {
    font-size: 0.78rem;
    color: var(--danger);
    font-style: italic;
  }

  .check-label {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    cursor: pointer;
    text-transform: none;
    letter-spacing: 0;
    font-family: var(--body);
    font-size: 0.9rem;
    color: var(--text);
    font-style: italic;
  }

  .check-label input[type='checkbox'] {
    width: 15px; height: 15px;
    accent-color: var(--burgundy);
  }

  .form-actions { display: flex; gap: 0.75rem; margin-top: 0.25rem; }

  .btn-cancel {
    flex: 1;
    padding: 0.6rem;
    background: transparent;
    border: 1px solid var(--border-dark);
    color: var(--muted);
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    transition: all 0.15s;
  }
  .btn-cancel:hover:not(:disabled) { border-color: var(--ink); color: var(--ink); }

  .btn-save {
    flex: 2;
    padding: 0.6rem;
    background: var(--burgundy);
    border: none;
    color: #faf6ee;
    border-radius: var(--radius);
    font-family: var(--body);
    font-size: 0.88rem;
    font-style: italic;
    letter-spacing: 0.02em;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    transition: background 0.15s;
  }
  .btn-save:hover:not(:disabled) { background: var(--burgundy-h); }

  .btn-cancel:disabled,
  .btn-save:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
