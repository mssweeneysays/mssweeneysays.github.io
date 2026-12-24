/* College Plan price and buttons follow the college's deadline, Eastern time (price book version 4).
   Page: <body data-college="Columbia" data-due="2027-01-01">. Buttons: a[data-plan]. Other spots: [data-plan-price], [data-plan-note], [data-due-line].
   More than 5 days left: $249. 5 or 4 days left: $349 (adds the $100 rush). 3 days or less: DM first. After the deadline: DM only. */
(function(){
var B=document.body,C=B.getAttribute('data-college'),D=B.getAttribute('data-due');if(!C||!D)return;
var RUSH='https://www.paypal.com/ncp/payment/PLB-ZQKS6GU2AF5G',DM='https://ig.me/m/mssweeneysays';
function day(s){var p=s.split('-').map(Number);return Date.UTC(p[0],p[1]-1,p[2])/864e5}
var n=day(D)-day(new Date().toLocaleDateString('en-CA',{timeZone:'America/New_York'}));
if(n>5)return;
var due=new Date(D+'T12:00:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'});
function each(q,f){Array.prototype.forEach.call(document.querySelectorAll(q),f)}
function btn(href,big,small){each('a[data-plan]',function(a){a.href=href;a.target='_blank';a.rel='noopener';
 var s=a.querySelector('span'),m=a.querySelector('small');if(s){s.textContent=big;if(m&&m.textContent.indexOf('$27')<0)m.textContent=small}else a.textContent=big})}
function put(q,t){t=t.replace(/ (\S+) (\S+)$/,'\u00a0$1\u00a0$2').replace(/\bI (?=\w)/g,'I\u00a0'); /* no single word alone on a last line */
 each(q,function(x){x.textContent=t})}
if(n>=0)put('[data-plan-price]','$349');
if(n>3){btn(RUSH,'College Plan · $349','Includes the rush for the '+due+' deadline');
 put('[data-plan-note]','$349 for '+C+', with the rush for the '+due+' deadline. You get the game plan within 48 hours of sending your student’s materials, and comments within 24 hours of sending the draft. I take 3 families at a time.')}
else if(n>=0){btn(DM,'College Plan · message me first','I’ll check there’s time before you pay');
 put('[data-plan-note]',C+' is due '+due+', so message me before you pay. If there’s time, it’s $349 with the rush: the game plan within 48 hours of getting your student’s materials, and comments within 24 hours of getting the draft.')}
else{put('[data-due-line]',C+' was due '+due+'.');btn(DM,'Message me about what’s next',C+' was due '+due);
 put('[data-plan-note]',C+' was due '+due+'. Message me about your student’s other colleges, or what comes next.');
 put('[data-plan-price]','$249')}
})();
