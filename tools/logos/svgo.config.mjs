// svgo para los logos: una cifra decimal en el lienzo de 1000 (sobra a cualquier tamaño en pantalla)
export default {
  multipass: true,
  floatPrecision: 1,
  plugins: [
    { name: "preset-default", params: { overrides: { removeViewBox: false, cleanupIds: false } } },
    "removeDimensions",
  ],
};
