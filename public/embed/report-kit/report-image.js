// Match the existing headline-stat labels to the report's existing chart labels.
const charts=new Map([
  ['days on market',/^Median days on market$/i],
  ['home sales',/^Homes sold$/i],
  ['homes for sale',/^Available homes$/i],
  ['home values',/^Median sale prices$/i],
  ['price per sq ft',/^Price per square foot$/i],
]);
export function reportImage(report,title=report?.headline){
  const stat=/\(\d{5}\) (.+?) (?:fell|rose|unchanged)\b/i.exec(title||'')?.[1].toLowerCase();
  const chart=charts.get(stat);
  return report?.sections?.find(s=>s.imageUrl&&(!chart||[s.alt,s.title].some(label=>chart.test(label||''))))?.imageUrl;
}
export function postImage(post){
  return post.monthlyReport?reportImage(post.monthlyReport,post.title):post.slideImages?.find(value=>typeof value==='string'&&value.trim());
}
