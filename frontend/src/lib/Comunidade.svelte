
<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import Cabecalho from '$lib/Cabecalho.svelte';
  import AvatarUsuario from '$lib/AvatarUsuario.svelte';
  import { obterToken, requisicao } from '$lib/api.js';
  import { montarRedes } from '$lib/contatos.js';

  const LIMITE = 12;
  const OBRAS_VISIVEIS = 4;
  const TEMPO_MAXIMO = 8000;

  let autenticado = $state(false);
  let acessoRestrito = $state(false);

  let leitores = $state([]);
  let pagina = $state(1);
  let temProxima = $state(false);

  let carregando = $state(true);
  let erro = $state('');
  let semEstante = $state(false);

  let ativo = true;
  let numeroConsulta = 0;

  /*
    Evita uma tela de carregamento infinita.

    O limite é apenas para a interface.
    Não altera o backend.
  */
  function comLimite(promessa) {
    let temporizador;

    const limite = new Promise((_, rejeitar) => {
      temporizador = setTimeout(() => {
        rejeitar(
          new Error(
            'A busca está demorando mais que o esperado.'
          )
        );
      }, TEMPO_MAXIMO);
    });

    return Promise.race([
      promessa,
      limite
    ]).finally(() => {
      clearTimeout(temporizador);
    });
  }

  function textoEmComum(total) {
    const quantidade = Number(total) || 0;

    return `${quantidade} ${
      quantidade === 1
        ? 'obra em comum'
        : 'obras em comum'
    }`;
  }

  /*
    BUSCA DIRETA DOS LEITORES

    Não espera /usuarios/me.
    A lista começa a carregar imediatamente.
  */
  async function carregar(novaPagina = 1) {
    if (!autenticado || acessoRestrito) {
      carregando = false;
      return;
    }

    const consulta = ++numeroConsulta;

    carregando = true;
    erro = '';
    semEstante = false;

    try {
      const dados = await comLimite(
        requisicao(
          `/leitores?pagina=${novaPagina}&limite=${LIMITE}`
        )
      );

      if (
        !ativo ||
        consulta !== numeroConsulta
      ) {
        return;
      }

      // Aceita tanto uma lista direta quanto
      // uma resposta com a propriedade leitores.
      let resultados;

      if (Array.isArray(dados)) {
        resultados = dados;
      } else if (Array.isArray(dados?.leitores)) {
        resultados = dados.leitores;
      } else {
        throw new Error(
          'A resposta da Comunidade não está no formato esperado.'
        );
      }

      leitores = resultados;
      pagina = novaPagina;

      temProxima =
        typeof dados?.tem_proxima === 'boolean'
          ? dados.tem_proxima
          : typeof dados?.temProxima === 'boolean'
            ? dados.temProxima
            : resultados.length === LIMITE;

    } catch (falha) {
      if (
        !ativo ||
        consulta !== numeroConsulta
      ) {
        return;
      }

      const mensagem =
        falha?.message ||
        'Não foi possível carregar os leitores.';

      leitores = [];
      temProxima = false;

      if (
        mensagem
          .toLowerCase()
          .includes('adicione pelo menos uma obra')
      ) {
        semEstante = true;
      } else {
        erro = mensagem;
      }

    } finally {
      if (
        ativo &&
        consulta === numeroConsulta
      ) {
        carregando = false;
      }
    }
  }

  /*
    VERIFICAÇÃO DO ADMINISTRADOR

    Executada em paralelo à busca dos leitores,
    sem atrasar o carregamento da Comunidade.
  */
  async function verificarAdministrador() {
    try {
      const usuario = await comLimite(
        requisicao('/usuarios/me')
      );

      if (!ativo) return;

      if (usuario?.is_admin === true) {
        acessoRestrito = true;
        numeroConsulta += 1;
        leitores = [];
        carregando = false;

        await goto('/admin', {
          replaceState: true
        });
      }

    } catch (falha) {
      // Esta verificação não deve travar a
      // busca principal dos leitores.
      console.warn(
        'Não foi possível verificar o perfil:',
        falha.message
      );
    }
  }

  function trocarPagina(novaPagina) {
    if (
      carregando ||
      acessoRestrito ||
      novaPagina < 1 ||
      (novaPagina > pagina && !temProxima)
    ) {
      return;
    }

    void carregar(novaPagina);

    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    });
  }

  function tentarNovamente() {
    if (carregando) return;

    void carregar(pagina);
  }

  onMount(() => {
    ativo = true;
    autenticado = Boolean(obterToken());

    if (!autenticado) {
      carregando = false;
    } else {
      // As duas consultas iniciam ao mesmo tempo.
      void carregar(1);
      void verificarAdministrador();
    }

    return () => {
      ativo = false;
      numeroConsulta += 1;
    };
  });
</script>

<Cabecalho />

<main class="cm-pagina">
  <p class="cm-subtitulo">
    ✦ LEITORES COM O SEU GOSTO ✦
  </p>

  <h1 class="cm-titulo">
    COMUNIDADE
  </h1>

  <p class="cm-descricao">
    Descubra leitores que têm obras em comum com a sua
    estante, do mais ao menos parecido.
  </p>

  {#if carregando}
    <div class="cm-estado" role="status">
      <h2>PROCURANDO LEITORES...</h2>

      <p>
        Buscando pessoas com gostos parecidos com os seus.
      </p>
    </div>

  {:else if !autenticado}
    <div class="cm-estado">
      <h2>ENTRE PARA CONHECER A COMUNIDADE!</h2>

      <p>
        Faça login para descobrir leitores com gostos
        parecidos com os seus.
      </p>

      <a class="cm-botao azul" href="/login">
        FAZER LOGIN
      </a>
    </div>

  {:else if acessoRestrito}
    <div class="cm-estado">
      <h2>ÁREA DE LEITORES</h2>

      <p>
        A conta administradora utiliza apenas
        o painel de gestão.
      </p>

      <a class="cm-botao azul" href="/admin">
        PAINEL ADMINISTRATIVO
      </a>
    </div>

  {:else if semEstante}
    <div class="cm-estado">
      <h2>SUA ESTANTE AINDA ESTÁ VAZIA</h2>

      <p>
        Adicione pelo menos uma obra à sua estante
        para descobrir leitores com o mesmo gosto.
      </p>

      <a class="cm-botao amarelo" href="/catalogo">
        EXPLORAR CATÁLOGO →
      </a>
    </div>

  {:else if erro}
    <div class="cm-estado" role="alert">
      <h2>NÃO FOI POSSÍVEL CARREGAR A COMUNIDADE</h2>

      <p>{erro}</p>

      <button
        class="cm-botao azul"
        type="button"
        onclick={tentarNovamente}
      >
        TENTAR NOVAMENTE
      </button>
    </div>

  {:else if leitores.length === 0}
    <div class="cm-estado">
      <h2>NENHUM LEITOR POR AQUI</h2>

      <p>
        {pagina > 1
          ? 'Não há mais leitores nesta página.'
          : 'Ainda não encontramos leitores com obras em comum com a sua estante. Adicione mais obras e volte aqui!'}
      </p>

      {#if pagina > 1}
        <button
          class="cm-botao claro"
          type="button"
          onclick={() => trocarPagina(pagina - 1)}
        >
          ← VOLTAR
        </button>
      {:else}
        <a class="cm-botao amarelo" href="/catalogo">
          EXPLORAR CATÁLOGO →
        </a>
      {/if}
    </div>

  {:else}
    <section
      class="cm-grade-leitores"
      aria-label="Leitores com obras em comum"
    >
      {#each leitores as leitor (leitor.id)}
        {@const redes = montarRedes(leitor)}
        {@const obras = Array.isArray(leitor.obras_em_comum)
          ? leitor.obras_em_comum
          : []}

        <article class="cm-leitor">
          <div class="cm-leitor-topo">
            <AvatarUsuario
              usuarioId={leitor.id}
              nome={leitor.nome_perfil}
              tamanho={58}
            />

            <div>
              <h3>{leitor.nome_perfil}</h3>

              <p class="cm-em-comum">
                ★ {textoEmComum(leitor.total_em_comum)}
              </p>

              {#if leitor.perfil_publico === false}
                <span class="selo-privado">
                  <svg
                    viewBox="0 0 24 24"
                    width="14"
                    height="14"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2.2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                  >
                    <rect
                      x="4"
                      y="10"
                      width="16"
                      height="11"
                      rx="2"
                    />

                    <path d="M8 10V7a4 4 0 0 1 8 0v3" />
                  </svg>

                  PERFIL PRIVADO
                </span>
              {/if}
            </div>
          </div>

          {#if obras.length}
            <div
              class="cm-chips"
              aria-label="Obras em comum"
            >
              {#each obras.slice(0, OBRAS_VISIVEIS) as titulo, indice (indice)}
                <span
                  class="cm-chip"
                  title={titulo}
                >
                  {titulo}
                </span>
              {/each}

              {#if obras.length > OBRAS_VISIVEIS}
                <span class="cm-chip mais">
                  +{obras.length - OBRAS_VISIVEIS}
                </span>
              {/if}
            </div>
          {/if}

          {#if redes.length}
            <div
              class="cm-redes"
              aria-label="Redes sociais"
            >
              {#each redes as rede (rede.chave)}
                {#if rede.href}
                  <a
                    class={`cm-rede ${rede.chave}`}
                    href={rede.href}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    <span aria-hidden="true">
                      {rede.icone}
                    </span>

                    {rede.texto}
                  </a>
                {:else}
                  <span class={`cm-rede ${rede.chave}`}>
                    <span aria-hidden="true">
                      {rede.icone}
                    </span>

                    {rede.texto}
                  </span>
                {/if}
              {/each}
            </div>
          {/if}

          <a
            class="cm-botao azul"
            href={`/perfil/${leitor.id}`}
          >
            VER PERFIL →
          </a>
        </article>
      {/each}
    </section>

    {#if pagina > 1 || temProxima}
      <nav
        class="cm-paginacao"
        aria-label="Navegação pelas páginas"
      >
        <button
          class="cm-botao amarelo"
          type="button"
          disabled={pagina <= 1 || carregando}
          onclick={() => trocarPagina(pagina - 1)}
        >
          ← ANTERIOR
        </button>

        <span>PÁGINA {pagina}</span>

        <button
          class="cm-botao amarelo"
          type="button"
          disabled={!temProxima || carregando}
          onclick={() => trocarPagina(pagina + 1)}
        >
          PRÓXIMA →
        </button>
      </nav>
    {/if}
  {/if}
</main>

<style>
  .selo-privado {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-top: 6px;
    padding: 4px 8px;
    border: 2px solid #292033;
    border-radius: 5px;
    background: #e2cdfb;
    color: #292033;
    font: 13px 'Bangers', Impact, sans-serif;
    letter-spacing: .4px;
  }
</style>
