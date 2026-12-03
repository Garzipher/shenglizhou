(() => {
  const select = document.getElementById('resume-template');
  const sheet = document.querySelector('.resume-sheet');
  const links = document.querySelectorAll('.resume-actions .resume-download');
  if (!select || !sheet || links.length !== 2) return;
  select.addEventListener('change', () => {
    const choice = select.value === '2' ? '2' : '1';
    sheet.dataset.template = choice;
    links.forEach((link, index) => {
      link.href = choice === '2' ? link.dataset.compactHref : link.dataset.navyHref;
      link.download = '周圣力_个人简历_模板' + choice + (index ? '.docx' : '.pdf');
    });
  });
})();
