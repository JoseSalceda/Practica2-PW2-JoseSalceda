<script>
  import { onMount } from 'svelte'
  import { auth, toastStore } from './lib/store.svelte.js'
  import Navbar from './components/Navbar.svelte'
  import Toast from './components/Toast.svelte'
  import Login from './pages/Login.svelte'
  import Products from './pages/Products.svelte'
  import Profile from './pages/Profile.svelte'
  import Admin from './pages/Admin.svelte'

  let currentPage = $state(location.hash.slice(1) || 'products')

  function handleHash() {
    currentPage = location.hash.slice(1) || 'products'
  }

  onMount(() => {
    window.addEventListener('hashchange', handleHash)
    return () => window.removeEventListener('hashchange', handleHash)
  })

  $effect(() => {
    if (!auth.token && currentPage !== 'login') {
      location.hash = 'login'
    }
    if (auth.token && currentPage === 'login') {
      location.hash = 'products'
    }
  })

  $effect(() => {
    if (auth.token && auth.user?.role !== 'admin' && currentPage === 'admin') {
      location.hash = 'products'
    }
  })
</script>

{#if auth.token}
  <Navbar {currentPage} />
{/if}

<main class:has-nav={!!auth.token}>
  {#if !auth.token}
    <Login />
  {:else if currentPage === 'products'}
    <Products />
  {:else if currentPage === 'profile'}
    <Profile />
  {:else if currentPage === 'admin' && auth.user?.role === 'admin'}
    <Admin />
  {:else}
    <Products />
  {/if}
</main>

<Toast />

<style>
  :global(*) {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }

  :global(:root) {
    --bg:           #f2ece0;
    --surface:      #faf6ee;
    --surface2:     #ece5d6;
    --border:       #d5c9b2;
    --border-dark:  #b8a88a;
    --ink:          #1c110a;
    --burgundy:     #7b1f2e;
    --burgundy-h:   #5e1722;
    --gold:         #b8841e;
    --success:      #2d5a3d;
    --danger:       #8b2020;
    --warning:      #a06820;
    --text:         #1c110a;
    --muted:        #7a6855;
    --display:      'Playfair Display', Georgia, serif;
    --body:         'Lora', Georgia, serif;
    --mono:         'Courier Prime', Courier, monospace;
    --radius:       3px;
    --radius-lg:    5px;
    --shadow:       0 2px 16px rgba(40, 15, 5, 0.10);
    --shadow-lg:    0 8px 40px rgba(40, 15, 5, 0.16);
  }

  :global(body) {
    background: var(--bg);
    color: var(--text);
    font-family: var(--body);
    line-height: 1.6;
    min-height: 100vh;
    /* subtle paper grain */
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)' opacity='0.03'/%3E%3C/svg%3E");
  }

  :global(button) {
    cursor: pointer;
    font-family: var(--body);
  }

  :global(input),
  :global(select),
  :global(textarea) {
    font-family: var(--body);
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
    padding: 0.55rem 0.85rem;
    border-radius: var(--radius);
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
    font-size: 0.9rem;
  }

  :global(input:focus),
  :global(select:focus),
  :global(textarea:focus) {
    border-color: var(--burgundy);
    box-shadow: 0 0 0 2px rgba(123, 31, 46, 0.08);
  }

  main {
    padding: 2rem 1.5rem;
    max-width: 1160px;
    margin: 0 auto;
  }

  main.has-nav {
    padding-top: calc(68px + 2rem);
  }

  @media (max-width: 640px) {
    main { padding: 1rem; }
    main.has-nav { padding-top: calc(60px + 1rem); }
  }
</style>
