async function buscarDados() {
  const hashtag = document.getElementById("inputHashtag").value;
  const divResultados = document.getElementById("resultados");
  const loading = document.getElementById("loading");

  if (!hashtag) {
    alert("Por favor, digite uma hashtag!");
    return;
  }

  divResultados.innerHTML = "";
  loading.style.display = "block";

  try {
    const response = await fetch(`http://127.0.0.1:8000/track/${hashtag}`);
    const data = await response.json();

    loading.style.display = "none";

    if (!data.resultados || data.resultados.length === 0) {
      divResultados.innerHTML = "<p>Nenhum vídeo encontrado.</p>";
      return;
    }

    data.resultados.forEach((video) => {
      const cardHtml = `
                        <div class="card">
                            <img src="${video.thumbnail}" alt="Capa do vídeo">
                            <div class="card-info">
                                <h3>${video.titulo}</h3>
                                <p>Canal: <strong>${video.canal}</strong></p>
                                <a href="${video.link}" target="_blank">Assistir no YouTube</a>
                            </div>
                        </div>
                    `;
      divResultados.innerHTML += cardHtml;
    });
  } catch (error) {
    console.error("Erro na requisição:", error);
    loading.style.display = "none";
    divResultados.innerHTML =
      "<p style='color: red;'>Erro ao buscar dados. O servidor Python está rodando?</p>";
  }
}
