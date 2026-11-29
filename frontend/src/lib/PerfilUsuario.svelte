
<script>
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import Cabecalho from '$lib/Cabecalho.svelte';
  import AvatarUsuario from '$lib/AvatarUsuario.svelte';
  import { obterToken, requisicao } from '$lib/api.js';
  import { montarRedes } from '$lib/contatos.js';

  let { id } = $props();

  const STATUS = [
    'Todos',
    'Lido',
    'Lendo',
    'Quero Ler',
    'Pausado'
  ];

  let autenticado = $state(false);
  let carregando = $state(true);
  let acessoRestrito = $state(false);

  let perfil = $state(null);
  let itens = $state([]);
  let emComum = $state([]);

  let privada = $state(false);
  let filtroStatus = $state('Todos');
  let mostrarTodasComuns = $state(false);

  let erro = $state('');
  let aviso = $state('');

  let redes = $derived(
    privada ? [] : montarRedes(perfil)
  );

  let itensFiltrados = $derived(
    filtroStatus === 'Todos'
      ? itens
      : itens.filter(
          (item) => item.status === filtroStatus
        )
  );

  let primeirasObras = $derived(
    emComum.slice(0, 4)
  );

  let obrasRestantes = $derived(
    emComum.slice(4)
  );

  function quantidadeStatus(status) {
    return status === 'Todos'
      ? itens.length
      : itens.filter(
          (item) => item.status === status
        ).length;
  }

  function corStatus(status) {
    const cores = {
      'Quero Ler': '#ffdc12',
      'Lendo': '#04bff2',
      'Lido': '#823cf2',
      'Pausado': '#ff456b'
    };

    return cores[status] || '#823cf2';
  }

  function porcentagem(item) {
    return Math.max(
      0,
      Math.min(
        100,
        Number(item?.progresso) || 0
      )
    );
  }

  function formatarNota(nota) {
    return Number(nota).toLocaleString('pt-BR');
  }

  async function carregar() {
    autenticado = Boolean(obterToken());

    if (!autenticado) {
      carregando = false;
      return;
    }

    carregando = true;
    erro = '';
    aviso = '';

    try {
      const eu = await requisicao('/usuarios/me');

      if (eu.is_admin === true) {
        acessoRestrito = true;

        await goto('/admin', {
          replaceState: true
        });

        return;
      }

      if (Number(eu.id) === Number(id)) {
        await goto('/minha-estante', {
          replaceState: true
        });

        return;
      }

      const idSeguro = encodeURIComponent(id);

      perfil = await requisicao(
        `/usuarios/${idSeguro}`
      );

      privada = perfil.perfil_publico === false;

      /*
        Se o perfil for privado, não solicitamos
        sua estante completa.

        Somente as obras em comum são consultadas.
      */

      const [estante, comum] = await Promise.allSettled([
        privada
          ? Promise.resolve([])
          : requisicao(
              `/usuarios/${idSeguro}/estante`
            ),

        requisicao(
          `/usuarios/${idSeguro}/obras-em-comum`
        )
      ]);

      if (estante.status === 'fulfilled') {
        itens = Array.isArray(estante.value)
          ? estante.value
          : [];
      } else {
        itens = [];

        aviso =
          estante.reason?.message ||
          'Não foi possível carregar a estante.';
      }

      if (comum.status === 'fulfilled') {
        emComum = Array.isArray(comum.value)
          ? comum.value
          : [];
      } else {
        emComum = [];

        aviso =
          comum.reason?.message ||
          'Não foi possível carregar as obras em comum.';
      }
    } catch (falha) {
      erro = falha.message;
    } finally {
      carregando = false;
    }
  }

  onMount(() => {
    void carregar();
  });
</script>

<!-- CARD DA ESTANTE PÚBLICA -->

{#snippet cardObra(obra, item)}
  <article class="obra-card">
    <a
      class="obra-capa"
      href={`/obra/${obra.id}`}
      aria-label={`Ver detalhes de ${obra.titulo}`}
    >
      {#if obra.capa_url}
        <img
          src={obra.capa_url}
          alt={`Capa de ${obra.titulo}`}
          loading="lazy"
        />
      {:else}
        <div class="capa-ausente">
          CAPA INDISPONÍVEL
        </div>
      {/if}

      <span
        class="etiqueta-tipo"
        class:hq={obra.tipo_obra === 'HQ'}
      >
        {obra.tipo_obra === 'HQ'
          ? 'HQ'
          : 'MANGÁ'}
      </span>
    </a>

    <div
      class="faixa-status"
      style:background={corStatus(item.status)}
      class:status-escuro={item.status === 'Lido'}
    >
      <strong>
        {item.status.toUpperCase()}
      </strong>

      <span>
        {Math.round(porcentagem(item))}%
      </span>
    </div>

    <div class="obra-conteudo">
      <h3>{obra.titulo}</h3>

      <p class="editora">
        {obra.editora || 'Editora não informada'}
      </p>

      <div class="progresso">
        <div class="progresso-linha">
          <span>PROGRESSO</span>

          <strong>
            {Math.round(porcentagem(item))}%
          </strong>
        </div>

        <div class="barra-progresso">
          <div
            style:width={`${porcentagem(item)}%`}
            style:background={corStatus(item.status)}
          ></div>
        </div>

        <small>
          {item.volumes_lidos ?? 0}/{obra.total_volumes ?? 0}
          {Number(obra.total_volumes) === 1
            ? 'volume'
            : 'volumes'}
        </small>
      </div>

      {#if item.nota != null}
        <p class="nota">
          ★ {formatarNota(item.nota)}/5
        </p>
      {/if}

      {#if item.resenha && !item.resenha_bloqueada}
        <p class="resenha">
          “{item.resenha}”
        </p>
      {/if}

      {#if obra.na_estante}
        <span class="na-estante">
          ✓ NA SUA ESTANTE
        </span>
      {/if}

      <a
        class="detalhes"
        href={`/obra/${obra.id}`}
      >
        VER DETALHES →
      </a>
    </div>
  </article>
{/snippet}

<!--
  CARD EXCLUSIVO PARA PERFIS PRIVADOS

  Exibe somente:
  - Capa
  - Tipo da obra
  - Título
  - Editora
  - Link para os detalhes

  Sem a etiqueta "OBRA EM COMUM".
-->

{#snippet cardEmComum(obra)}
  <article class="obra-card">
    <a
      class="obra-capa"
      href={`/obra/${obra.id}`}
      aria-label={`Ver detalhes de ${obra.titulo}`}
    >
      {#if obra.capa_url}
        <img
          src={obra.capa_url}
          alt={`Capa de ${obra.titulo}`}
          loading="lazy"
        />
      {:else}
        <div class="capa-ausente">
          CAPA INDISPONÍVEL
        </div>
      {/if}

      <span
        class="etiqueta-tipo"
        class:hq={obra.tipo_obra === 'HQ'}
      >
        {obra.tipo_obra === 'HQ'
          ? 'HQ'
          : 'MANGÁ'}
      </span>
    </a>

    <div class="obra-conteudo">
      <h3>{obra.titulo}</h3>

      <p class="editora">
        {obra.editora || 'Editora não informada'}
      </p>

      <a
        class="detalhes"
        href={`/obra/${obra.id}`}
      >
        VER DETALHES →
      </a>
    </div>
  </article>
{/snippet}

<Cabecalho />

<main class="cm-pagina pagina-perfil">

  <!-- BOTÃO VOLTAR -->

  <div class="voltar">
    <a href="/comunidade">
      ← COMUNIDADE
    </a>
  </div>

  {#if carregando}
    <div class="cm-estado" role="status">
      CARREGANDO PERFIL...
    </div>

  {:else if !autenticado}
    <div class="cm-estado">
      <h2>FAÇA LOGIN!</h2>

      <p>
        Entre na sua conta para conhecer outros leitores.
      </p>

      <a class="cm-botao azul" href="/login">
        FAZER LOGIN
      </a>
    </div>

  {:else if acessoRestrito}
    <div class="cm-estado">
      <h2>ÁREA DE LEITORES</h2>

      <p>
        O administrador utiliza apenas o painel de gestão.
      </p>

      <a class="cm-botao azul" href="/admin">
        PAINEL ADMINISTRATIVO
      </a>
    </div>

  {:else if !perfil}
    <div class="cm-estado" role="alert">
      <h2>PERFIL INDISPONÍVEL</h2>

      <p>
        {erro || 'Não foi possível carregar este perfil.'}
      </p>

      <a
        class="cm-botao azul"
        href="/comunidade"
      >
        VOLTAR À COMUNIDADE
      </a>
    </div>

  {:else}

    <!-- PERFIL DO USUÁRIO -->

    <section class="perfil-card">
      <div class="perfil-superior">
        <AvatarUsuario
          usuarioId={perfil.id}
          nome={perfil.nome_perfil}
          tamanho={58}
        />

        <div class="perfil-info">
          <h1>{perfil.nome_perfil}</h1>

          <span class="comum-badge">
            ★ {emComum.length}
            {emComum.length === 1
              ? 'OBRA EM COMUM'
              : 'OBRAS EM COMUM'}
          </span>

          {#if redes.length}
            <div class="cm-redes">
              {#each redes as rede (rede.chave)}
                {#if rede.href}
                  <a
                    class={`cm-rede ${rede.chave}`}
                    href={rede.href}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {rede.icone} {rede.texto}
                  </a>
                {:else}
                  <span class={`cm-rede ${rede.chave}`}>
                    {rede.icone} {rede.texto}
                  </span>
                {/if}
              {/each}
            </div>
          {/if}
        </div>
      </div>

      <!-- RESUMO DAS OBRAS EM COMUM -->

      <div class="resumo-obras">
        <h2>
          ✦ OBRAS QUE VOCÊS TÊM EM COMUM
        </h2>

        {#if emComum.length === 0}
          <p class="nenhuma-obra">
            Vocês ainda não têm obras em comum.
          </p>
        {:else}
          <div class="obras-resumo-lista">
            {#each primeirasObras as obra (obra.id)}
              <a
                href={`/obra/${obra.id}`}
                class="chip-obra"
              >
                {obra.titulo}
              </a>
            {/each}
          </div>

          {#if obrasRestantes.length > 0}
            <button
              type="button"
              class="expandir-obras"
              aria-expanded={mostrarTodasComuns}
              onclick={() =>
                mostrarTodasComuns = !mostrarTodasComuns
              }
            >
              {mostrarTodasComuns
                ? '− VER MENOS'
                : `+ VER MAIS (${obrasRestantes.length})`}
            </button>

            {#if mostrarTodasComuns}
              <ul class="lista-obras-extras">
                {#each obrasRestantes as obra (obra.id)}
                  <li>
                    <a href={`/obra/${obra.id}`}>
                      {obra.titulo}
                    </a>
                  </li>
                {/each}
              </ul>
            {/if}
          {/if}
        {/if}
      </div>
    </section>

    {#if aviso}
      <p class="cm-aviso erro" role="alert">
        {aviso}
      </p>
    {/if}

    {#if privada}

      <!-- MENSAGEM CENTRALIZADA DE PERFIL PRIVADO -->

      <div class="aviso-privado-container">
        <p class="aviso-privado">
          <svg
            viewBox="0 0 24 24"
            width="16"
            height="16"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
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

            <path
              d="M8 10V7a4 4 0 0 1 8 0v3"
            />
          </svg>

          Perfil privado - apenas obras em comum
          podem ser visualizadas.
        </p>
      </div>

      <!-- OBRAS EM COMUM DO PERFIL PRIVADO -->

      <div class="titulo-estante">
        <span class="linha"></span>

        <h2>
          ✦ OBRAS EM COMUM ✦
        </h2>

        <span class="linha"></span>
      </div>

      {#if emComum.length === 0}
        <div class="cm-estado">
          Vocês ainda não têm obras em comum.
        </div>
      {:else}
        <section
          class="grade-obras"
          aria-label="Obras em comum do perfil privado"
        >
          {#each emComum as obra (obra.id)}
            {@render cardEmComum(obra)}
          {/each}
        </section>
      {/if}

    {:else}

      <!-- PERFIL PÚBLICO: NÃO ALTERADO -->

      <div class="titulo-estante">
        <span class="linha"></span>

        <h2>
          ✦ ESTANTE DE {perfil.nome_perfil} ✦
        </h2>

        <span class="linha"></span>
      </div>

      <div
        class="filtros-status"
        aria-label="Filtrar estante por status"
      >
        {#each STATUS as status (status)}
          <button
            type="button"
            class:ativo={filtroStatus === status}
            onclick={() => filtroStatus = status}
          >
            {status.toUpperCase()}

            <span>
              {quantidadeStatus(status)}
            </span>
          </button>
        {/each}
      </div>

      {#if itensFiltrados.length === 0}
        <div class="cm-estado">
          Nenhuma obra encontrada neste filtro.
        </div>
      {:else}
        <section
          class="grade-obras"
          aria-label="Estante do leitor"
        >
          {#each itensFiltrados as item (item.id)}
            {@render cardObra(item.obra, item)}
          {/each}
        </section>
      {/if}

    {/if}
  {/if}
</main>

<style>
  .pagina-perfil {
    padding-bottom: 65px;
  }

  /* BOTÃO DE VOLTAR */

  .voltar {
    margin-bottom: 20px;
  }

  .voltar a {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 43px;
    padding: 10px 15px;
    background: #fff9f2;
    border: 2px solid #292033;
    border-radius: 8px;
    box-shadow: 4px 4px #292033;
    color: #292033;
    font: 18px/1.2 'Bangers', Impact, sans-serif;
    letter-spacing: .3px;
    text-decoration: none;
  }

  .voltar a:hover {
    background: #f3e9ff;
  }

  .voltar a:focus-visible {
    outline: 3px solid #823cf2;
    outline-offset: 3px;
  }

  /* PERFIL SUPERIOR */

  .perfil-card {
    background: #fff9f2;
    border: 3px solid #292033;
    border-radius: 12px;
    box-shadow: 5px 6px #292033;
    padding: 18px 20px;
    margin-bottom: 27px;
  }

  .perfil-superior {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .perfil-info {
    flex: 1;
    min-width: 0;
  }

  .perfil-info h1 {
    margin: 0 0 8px;
    font: 29px/1.15 'Bangers', Impact, sans-serif;
    color: #292033;
    overflow-wrap: anywhere;
  }

  .comum-badge {
    display: inline-flex;
    align-items: center;
    background: #823cf2;
    color: white;
    border: 2px solid #292033;
    border-radius: 7px;
    padding: 5px 10px;
    font: 15px 'Bangers', Impact, sans-serif;
  }

  .perfil-info :global(.cm-redes) {
    margin-top: 8px;
  }

  /* RESUMO DAS OBRAS EM COMUM */

  .resumo-obras {
    margin-top: 17px;
    padding-top: 15px;
    border-top: 1px solid #e1d7e5;
  }

  .resumo-obras h2 {
    margin: 0 0 12px;
    font: 19px 'Bangers', Impact, sans-serif;
    color: #823cf2;
  }

  .obras-resumo-lista {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }

  .chip-obra {
    display: inline-block;
    max-width: 100%;
    padding: 6px 10px;
    background: #ffdc12;
    color: #292033;
    border: 2px solid #292033;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 800;
    text-decoration: none;
    overflow-wrap: anywhere;
  }

  .chip-obra:hover {
    background: #ffe974;
  }

  .nenhuma-obra {
    margin: 0;
    color: #948599;
    font-size: 13px;
  }

  /* VER MAIS / VER MENOS */

  .expandir-obras {
    display: inline-flex;
    align-items: center;
    margin-top: 12px;
    padding: 6px 0;
    background: transparent;
    color: #823cf2;
    border: 0;
    cursor: pointer;
    font: 16px 'Bangers', Impact, sans-serif;
    letter-spacing: .4px;
  }

  .expandir-obras:hover {
    text-decoration: underline;
  }

  .expandir-obras:focus-visible {
    outline: 2px solid #823cf2;
    outline-offset: 4px;
  }

  .lista-obras-extras {
    display: grid;
    grid-template-columns: repeat(
      2,
      minmax(0, 1fr)
    );
    column-gap: 20px;
    row-gap: 8px;
    margin: 12px 0 0;
    padding: 14px 20px 14px 30px;
    background: #faf5ff;
    border: 1px solid #dfd2ec;
    border-radius: 8px;
  }

  .lista-obras-extras li {
    color: #823cf2;
    font-size: 13px;
    overflow-wrap: anywhere;
  }

  .lista-obras-extras a {
    color: #292033;
    text-decoration: none;
  }

  .lista-obras-extras a:hover {
    color: #823cf2;
    text-decoration: underline;
  }

  /* PERFIL PRIVADO */

  .aviso-privado-container {
    display: flex;
    justify-content: center;
    margin: 20px 0 26px;
  }

  .aviso-privado {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    max-width: 100%;
    padding: 9px 14px;
    margin: 0;
    background: #faf5ff;
    border: 1px solid #dfd2ec;
    border-radius: 8px;
    color: #746382;
    font-size: 13px;
    text-align: center;
    line-height: 1.5;
  }

  .aviso-privado svg {
    flex-shrink: 0;
    color: #823cf2;
  }

  /* TÍTULO DA ESTANTE */

  .titulo-estante {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 15px;
    margin: 28px 0 22px;
  }

  .titulo-estante .linha {
    height: 2px;
    flex: 1;
    background: #e0d6df;
  }

  .titulo-estante h2 {
    margin: 0;
    color: #292033;
    font: 31px/1.2 'Bangers', Impact, sans-serif;
    letter-spacing: .5px;
    text-align: center;
    overflow-wrap: anywhere;
  }

  /* FILTROS DO PERFIL PÚBLICO */

  .filtros-status {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 23px;
  }

  .filtros-status button {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 9px 12px;
    background: #fff9f2;
    border: 2px solid #292033;
    border-radius: 7px;
    box-shadow: 3px 3px #292033;
    font: 17px 'Bangers', Impact, sans-serif;
    cursor: pointer;
  }

  .filtros-status button.ativo {
    background: #ffdc12;
  }

  .filtros-status button span {
    padding: 2px 6px;
    border-radius: 4px;
    background: #e8e0eb;
    font: bold 11px Arial, sans-serif;
  }

  /* CARDS DAS OBRAS */

  .grade-obras {
    display: grid;
    grid-template-columns: repeat(
      4,
      minmax(0, 1fr)
    );
    gap: 20px;
    align-items: stretch;
  }

  .obra-card {
    min-width: 0;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    border: 3px solid #292033;
    border-radius: 11px;
    box-shadow: 5px 6px #292033;
    background: #fff9f2;
  }

  .obra-capa {
    display: block;
    position: relative;
    width: 100%;
    height: 265px;
    flex-shrink: 0;
    background: #e5dce9;
    overflow: hidden;
  }

  .obra-capa img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .capa-ausente {
    display: grid;
    place-items: center;
    height: 100%;
    padding: 15px;
    font: 20px 'Bangers', Impact, sans-serif;
    text-align: center;
  }

  .etiqueta-tipo {
    position: absolute;
    right: 9px;
    top: 9px;
    background: #04bff2;
    padding: 5px 8px;
    border: 2px solid #292033;
    border-radius: 6px;
    font: 15px 'Bangers', Impact, sans-serif;
    box-shadow: 2px 2px #292033;
  }

  .etiqueta-tipo.hq {
    background: #ff456b;
    color: white;
  }

  .faixa-status {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 9px;
    padding: 7px 10px;
    color: #292033;
    border-top: 2px solid #292033;
    border-bottom: 2px solid #292033;
    font: 15px 'Bangers', Impact, sans-serif;
  }

  .faixa-status.status-escuro {
    color: white;
  }

  .obra-conteudo {
    display: flex;
    flex-direction: column;
    flex: 1;
    gap: 8px;
    padding: 12px;
  }

  .obra-conteudo h3 {
    margin: 0;
    min-height: 2.2em;
    font: 22px/1.08 'Bangers', Impact, sans-serif;
    overflow-wrap: anywhere;
  }

  .editora {
    margin: 0;
    color: #948599;
    font-size: 12px;
  }

  .progresso {
    margin-top: 5px;
  }

  .progresso-linha {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 5px;
    font: 15px 'Bangers', Impact, sans-serif;
  }

  .barra-progresso {
    height: 12px;
    border: 2px solid #292033;
    border-radius: 10px;
    background: #ece5ed;
    overflow: hidden;
  }

  .barra-progresso div {
    height: 100%;
  }

  .progresso small {
    display: block;
    color: #978a9d;
    margin-top: 5px;
    font-size: 11px;
  }

  .nota {
    color: #e6aa00;
    margin: 0;
    font-weight: 800;
  }

  .resenha {
    font-size: 12px;
    color: #75687c;
    line-height: 1.45;
    overflow-wrap: anywhere;
  }

  .na-estante {
    display: inline-block;
    align-self: flex-start;
    padding: 4px 7px;
    background: #ffdc12;
    border: 1px solid #292033;
    border-radius: 5px;
    font: 12px 'Bangers', Impact, sans-serif;
  }

  .detalhes {
    margin-top: auto;
    padding-top: 8px;
    color: #823cf2;
    font: 16px 'Bangers', Impact, sans-serif;
    text-decoration: underline;
  }

  /* RESPONSIVIDADE */

  @media (max-width: 1000px) {
    .grade-obras {
      grid-template-columns: repeat(
        3,
        minmax(0, 1fr)
      );
    }
  }

  @media (max-width: 720px) {
    .grade-obras {
      grid-template-columns: repeat(
        2,
        minmax(0, 1fr)
      );
      gap: 14px;
    }

    .titulo-estante h2 {
      font-size: 26px;
    }
  }

  @media (max-width: 480px) {
    .perfil-card {
      padding: 15px;
    }

    .perfil-info h1 {
      font-size: 25px;
    }

    .titulo-estante .linha {
      display: none;
    }

    .lista-obras-extras {
      grid-template-columns: 1fr;
    }

    .grade-obras {
      grid-template-columns: 1fr;
    }

    .obra-capa {
      height: 315px;
    }

    .aviso-privado {
      font-size: 12px;
    }
  }
</style>
