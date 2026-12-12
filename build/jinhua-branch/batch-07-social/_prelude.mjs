async function getPage() {
  const entry = (await listTaskSpaces()).find((s) => s.id === 11);
  if (entry && entry.ownership === 'agentDelegatedToUser') {
    await takeOverTaskSpace(11);
  } else if (entry && entry.ownership !== 'agent') {
    await claimTaskSpace(11);
  }
  const task = await taskSpace(11);
  let page = (await task.pages())[0];
  if (!page) {
    const tabs = await task.tabs();
    page = await task.adopt(tabs[0].page);
  }
  return { task, page };
}
