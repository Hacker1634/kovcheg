const models = new Map([
  ["common","bronze"],["rare","silver"],["epic","gold"],
  ["consolation","bronze"],["seasonal","rainbow"],["legendary","rainbow"],
  ["winter-ice","ice"],["winter-seasonal","festive"],
]);

export const KOVBOX_MODELS = [...new Set(models.values())];

export function kovboxModelName(code) {
  return models.get(code);
}

export function kovboxPoster(code) {
  const model = kovboxModelName(code);
  return model ? new URL("../media/kovboxes/" + model + "-still.webp", import.meta.url).pathname : null;
}
