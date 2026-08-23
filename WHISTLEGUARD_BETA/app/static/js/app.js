document.querySelectorAll('.dropzone').forEach(zone=>{
  const input=zone.querySelector('input');
  input?.addEventListener('change',()=>{
    if(input.files.length) zone.querySelector('strong').textContent=input.files[0].name;
  });
});
