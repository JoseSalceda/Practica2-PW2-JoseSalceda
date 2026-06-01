<script>
  import { auth } from '../lib/store.svelte.js'

  let { currentPage } = $props()

  const isAdmin = $derived(auth.user?.role === 'admin')

  function logout() {
    auth.logout()
    location.hash = 'login'
  }
</script>

<nav>
  <div class="stripe"></div>
  <div class="nav-inner">
    <a href="#products" class="brand" aria-label="Folio inicio">
      <svg width="18" height="22" viewBox="0 0 18 22" fill="none" aria-hidden="true">
        <rect x="2" y="1" width="12" height="18" rx="1" stroke="currentColor" stroke-width="1.5"/>
        <path d="M5 6h6M5 9h6M5 12h4" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
        <rect x="4" y="1" width="10" height="18" rx="1" fill="currentColor" opacity="0.06"/>
      </svg>
      <span class="brand-name">Folio</span>
      <span class="brand-sub">librería</span>
    </a>

    <div class="divider-v"></div>

    <div class="nav-links">
      <a href="#products" class:active={currentPage === 'products'}>Catálogo</a>
      <a href="#profile"  class:active={currentPage === 'profile'}>Mi cuenta</a>
      {#if isAdmin}
        <a href="#admin" class:active={currentPage === 'admin'}>Gestión</a>
      {/if}
    </div>

    <div class="nav-right">
      <span class="user-label">
        {#if isAdmin}<span class="role-pip admin"></span>{:else}<span class="role-pip"></span>{/if}
        {auth.user?.username}
      </span>
      <button class="btn-exit" onclick={logout}>Salir</button>
    </div>
  </div>
</nav>

<style>
  nav {
    position: fixed;
    top: 0; left: 0; right: 0;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    z-index: 100;
    box-shadow: 0 1px 8px rgba(40,15,5,0.06);
  }

  .stripe {
    height: 3px;
    background: var(--burgundy);
  }

  .nav-inner {
    max-width: 1160px;
    margin: 0 auto;
    height: 65px;
    padding: 0 1.5rem;
    display: flex;
    align-items: center;
    gap: 1.25rem;
  }

  .brand {
    display: flex;
    align-items: baseline;
    gap: 0.45rem;
    text-decoration: none;
    color: var(--burgundy);
    flex-shrink: 0;
  }

  .brand-name {
    font-family: var(--display);
    font-size: 1.25rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    line-height: 1;
    color: var(--ink);
  }

  .brand-sub {
    font-family: var(--body);
    font-size: 0.72rem;
    font-style: italic;
    color: var(--muted);
    letter-spacing: 0.03em;
  }

  .divider-v {
    width: 1px;
    height: 22px;
    background: var(--border);
    flex-shrink: 0;
  }

  .nav-links {
    display: flex;
    gap: 0;
    flex: 1;
  }

  .nav-links a {
    text-decoration: none;
    color: var(--muted);
    padding: 0.4rem 0.9rem;
    font-family: var(--body);
    font-size: 0.88rem;
    letter-spacing: 0.02em;
    transition: color 0.15s;
    position: relative;
  }

  .nav-links a::after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 0.9rem;
    right: 0.9rem;
    height: 2px;
    background: var(--burgundy);
    transform: scaleX(0);
    transition: transform 0.2s ease;
  }

  .nav-links a:hover { color: var(--ink); }
  .nav-links a.active { color: var(--burgundy); font-weight: 500; }
  .nav-links a.active::after { transform: scaleX(1); }

  .nav-right {
    display: flex;
    align-items: center;
    gap: 0.9rem;
    margin-left: auto;
    flex-shrink: 0;
  }

  .user-label {
    font-size: 0.83rem;
    color: var(--muted);
    font-style: italic;
    display: flex;
    align-items: center;
    gap: 0.35rem;
  }

  .role-pip {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--border-dark);
    flex-shrink: 0;
  }
  .role-pip.admin { background: var(--burgundy); }

  .btn-exit {
    background: transparent;
    border: 1px solid var(--border-dark);
    color: var(--muted);
    padding: 0.3rem 0.8rem;
    border-radius: var(--radius);
    font-size: 0.82rem;
    font-family: var(--body);
    letter-spacing: 0.02em;
    transition: all 0.15s;
  }

  .btn-exit:hover {
    border-color: var(--danger);
    color: var(--danger);
    background: rgba(139, 32, 32, 0.04);
  }

  @media (max-width: 640px) {
    .nav-inner { height: 58px; padding: 0 1rem; }
    .brand-sub, .divider-v, .user-label { display: none; }
    .nav-links a { padding: 0.4rem 0.65rem; font-size: 0.83rem; }
  }
</style>
