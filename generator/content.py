# Editorial content for the The Food Gap preview.
# Every figure below comes from Chris H's report "Beyond the Food Desert" (June 2026)
# or from the primary source named next to it. Bracket numbers [n] refer to the
# report's Works Cited list (WORKS below). Do not add figures without a source.

WORKS = {
 1: "U.S. Department of Agriculture, Economic Research Service. Food Access Research Atlas: documentation and data (2019 store data; updates discontinued). ers.usda.gov/data-products/food-access-research-atlas",
 2: "U.S. Department of Agriculture, Economic Research Service. Household Food Security in the United States in 2024 (released December 2025). ers.usda.gov",
 4: "Feeding America. Map the Meal Gap 2025 (2023 data). feedingamerica.org/research/map-the-meal-gap",
 5: "North Texas Food Bank and Tarrant Area Food Bank. Joint release on Map the Meal Gap 2025 findings for Texas and the 25-county DFW region (May 2025). ntfb.org; tafb.org",
 6: "Parkland Health and Dallas County Health and Human Services. Dallas County 2025 Community Health Needs Assessment. parklandhealth.org",
 7: "City of Dallas. Urban agriculture and food access planning materials, including the share of residents living in food-desert census tracts. dallascityhall.com",
 8: "FMI, The Food Industry Association. Food industry facts and annual operations survey: U.S. food-retail net profit margin, 2024. fmi.org",
 9: "H-E-B Newsroom. Announcements and openings of Joe V's Smart Shop locations in Dallas and North Texas (2022–2025). heb.com/newsroom",
 10: "KERA News. Reporting on southern Dallas grocery incentives, including the Tom Thumb at RedBird package and the earlier unclaimed $3 million program (2023–2025). kera.org",
 11: "FOX 4 News (KDFW). Reporting on the 2024 closures of two Save A Lot stores in southern Dallas and remaining fresh-food options.",
 12: "The Dallas Morning News. Reporting on the October 2025 closure of Cash Saver in West Dallas, including operator and council statements.",
 15: "Allcott, H., R. Diamond, J.-P. Dubé, J. Handbury, I. Rahkovsky, and M. Schnell. “Food Deserts and the Causes of Nutritional Inequality.” Quarterly Journal of Economics 134(4), 2019.",
 16: "Cooksey-Stowers, K., M. B. Schwartz, and K. D. Brownell. “Food Swamps Predict Obesity Rates Better Than Food Deserts in the United States.” International Journal of Environmental Research and Public Health 14(11), 2017.",
 17: "Washington, Karen. Interview: “It's Not a Food Desert, It's Food Apartheid.” Guernica, 2018.",
 18: "Johns Hopkins Center for a Livable Future and the Baltimore Food Policy Initiative. Baltimore food-environment reports and “Healthy Food Priority Areas.” clf.jhsph.edu",
 21: "Institute for Local Self-Reliance. Dollar-store research and municipal policy tracker. ilsr.org",
 26: "Tarrant Area Food Bank. Operations and budget materials; medically tailored meals program; statements on LFPA impacts (2025). tafb.org",
 25: "Coverage and USDA notices on the 2025 cancellation of the Local Food Purchase Assistance (LFPA) cooperative agreements.",
 27: "North Texas Food Bank. History and service-area data; Fulfilling Futures strategic plan (May 2025). ntfb.org",
 28: "Bonton Farms. Organizational history, program materials, and related coverage, including the Bonton Farms Act and the 2016 Pegasus Prize. bontonfarms.org",
 29: "PBS NewsHour. Profile of Paul Quinn College's WE Over Me Farm and president Michael Sorrell. pbs.org",
 62: "Dallas Area Rapid Transit. GoLink on-demand service documentation. dart.org",
 72: "Jubilee Park & Community Center (Dallas). Program materials. jubileecenter.org",
 73: "Crossroads Community Services (Dallas). Program materials. ccsdallas.org",
 74: "Brother Bill's Helping Hand (West Dallas). Program materials, including the free grocery-store model. bbhh.org",
}

CHNA_URL = "https://www.parklandhealth.org/Uploads/Public/Documents/PDFs/CHNA/2025/2025_CHNA_REPORT_FINAL_2.pdf"
CHNA_CITE = ("Parkland Health and Dallas County Health and Human Services, <cite>Dallas County 2025 Community Health "
             "Needs Assessment</cite>, Section V.A “Life Expectancy,” p. 63 of 241, and Life Expectancy Figure 1, "
             "“Variances between ZIP Codes with Lowest and Highest Life Expectancy, Dallas County” (data: Vital "
             "Statistics and Census, 2016–2023).")
OPED_URL = "https://www.parklandhealth.org/Uploads/Public/Media/DMN%20-%20ZIP%20codes%20shouldn%E2%80%99t%20determine%20life%20expectancy.pdf"

REPORT = "Chris H, <cite>Beyond the Food Desert: How Dallas–Fort Worth, the United States, and Canada Can Rebuild Food Access for the Future</cite> (research report, June 2026)"

# CHNA Life Expectancy Figure 1 values (p. 63)
LE_BARS = [("75210",67.8,"low"),("75215",67.9,"low"),("75216",71.3,"low"),("75246",71.3,"low"),("75141",71.4,"low"),
           ("75230",82.9,"high"),("75052",83.2,"high"),("75225",83.8,"high"),("75080",84.6,"high"),("75205",85.0,"high"),
           ("County",77.2,"county")]

STORIES = [
 {
  "slug": "75210",
  "title": "17.2 years apart: ZIP 75210 and ZIP 75205",
  "kicker": "Dallas County · Fair Park and South Dallas",
  "dek": "Life expectancy in South Dallas's 75210 is 67.8 years. In Highland Park's 75205 it is 85.0. Food runs through almost every cause of that gap.",
  "date": "2026-11-29",
  "chart": "le",
  "body": """
<p>Residents of ZIP code 75210, South Dallas around Fair Park, have a life expectancy of <strong>67.8 years</strong>. Residents of ZIP code 75205, Highland Park and University Park, have a life expectancy of <strong>85.0 years</strong>. That is a <strong>17.2-year gap</strong> inside one county. The county overall is 77.2 years, below the national 78.4.<sup>[6]</sup></p>
<p>Parkland Health's leaders put the distance between the two ZIP codes at <strong>5.8 miles</strong>.<sup>[op-ed]</sup> Chris H's report describes it as about fifteen minutes by car.</p>
{chart}
<h2>Why food is part of the story</h2>
<p>No single cause explains a gap that size, and the report does not claim food does. But food runs through almost every contributing cause: diabetes, heart disease, kidney disease and the chronic stress of poverty. The county health assessment finds the heaviest combined burden of food-access barriers and chronic disease along the I-35 and I-45 corridors of southern Dallas, with diabetes, hypertension and obesity clustering in southern Dallas ZIP codes.<sup>[6]</sup></p>
<p>The food environments of the two ZIP codes are as different as their outcomes. 75205 has several full-service grocers within walking distance. In parts of South Dallas, after two Save A Lot stores closed in 2024, one on Lancaster Road and one near Fair Park, a single Fiesta Mart was left as the only nearby source of fresh produce.<sup>[11]</sup></p>
<h2>A map that was drawn, not found</h2>
<p>South Dallas/Fair Park is one of a set of historically Black and Hispanic neighborhoods, along with Bonton and Ideal, Joppa, Highland Hills, and parts of Oak Cliff and Pleasant Grove, that were graded “hazardous” on 1930s federal lending maps and later cut apart by Interstate 30, Interstate 45 and the S.M. Wright Freeway. The report traces how capital for homes, businesses and supermarkets flowed elsewhere for decades afterward.</p>
<p>Citywide, the City of Dallas reports that 36 percent of residents live in census tracts classified as food deserts, overwhelmingly in southern and western Dallas.<sup>[7]</sup> Dallas County has 454,140 food-insecure residents, 17.4 percent of the county and the fifth-largest food-insecure population of any U.S. county.<sup>[5]</sup></p>
<h2>Who is already working here</h2>
<p>Community groups have not waited. The report names Jubilee Park &amp; Community Center in Southeast Dallas<sup>[72]</sup>, Crossroads Community Services<sup>[73]</sup>, Bonton Farms<sup>[28]</sup> and Paul Quinn College's WE Over Me Farm<sup>[29]</sup> among the organizations working on food access in southern Dallas. Their leaders make the same point the report does: charity at any scale responds to a system failure; it does not repair it.</p>
<h2>How this connects to the map</h2>
<p>On this site, <a href="{base}/counties/tx/dallas-county/">Dallas County</a> has 91 food-desert census tracts in the USDA Food Access Research Atlas (2019). The county-level life expectancy figure on that page (75.4 years) comes from a different source, the CDC's USALEEP tract estimates, so it will not match the CHNA's 77.2-year county figure.</p>
""",
  "sources": ["chna", "oped", 5, 6, 7, 11, 28, 29, 72, 73],
 },
 {
  "slug": "dfw-third-in-the-nation",
  "title": "Third in the nation: hunger in Dallas–Fort Worth",
  "kicker": "North Texas",
  "dek": "1,316,420 people in the 25-county DFW region face food insecurity, including 441,860 children. Only Los Angeles and New York count more.",
  "date": "2026-11-29",
  "body": """
<p>In 2025 the region's two food banks, the North Texas Food Bank and the Tarrant Area Food Bank, released a joint analysis of Feeding America's Map the Meal Gap data. Texas leads the nation, with 17.6 percent of residents, about 5.4 million people, food insecure, including 22.2 percent of Texas children.<sup>[5]</sup></p>
<p>The 25 counties the two food banks serve contain <strong>1,316,420 food-insecure people</strong>, a 15.7 percent rate that ranks Dallas–Fort Worth <strong>third among U.S. metro areas</strong>, behind only Los Angeles and New York. The DFW figure rose 12 percent from 2022, while the regional economy boomed.<sup>[5]</sup></p>
<div class="factgrid">
 <div><b>441,860</b><span>DFW children food insecure (20.9%)</span></div>
 <div><b>454,140</b><span>Dallas County, 5th-largest of any U.S. county</span></div>
 <div><b>337,350</b><span>Tarrant County, 12th-largest</span></div>
 <div><b>~52%</b><span>of food-insecure DFW residents earn too much for SNAP</span></div>
</div>
<h2>Who carries it</h2>
<p>About 30 percent of Black residents in the region face food insecurity, up from 23 percent in 2022, along with about 21 percent of Hispanic residents and about 10 percent of White residents.<sup>[5]</sup> About 52 percent of food-insecure DFW residents earn too much to qualify for SNAP, so for most of them food banks and charitable programs are not a supplement to the safety net; they are the safety net.<sup>[5]</sup></p>
<h2>Price is part of it</h2>
<p>The average meal in DFW costs $3.41, about ten percent above the Texas average of $3.11 and approaching the national $3.58.<sup>[4, 5]</sup></p>
<h2>Not only a South Dallas problem</h2>
<p>Dallas and Tarrant counties hold about 60 percent of the region's food-insecure population. The other 23 counties hold another 524,930 people, many in suburbs and rural towns where need is less visible and services are thinner.<sup>[5]</sup> The Tarrant Area Food Bank serves 13 counties with 572,050 food-insecure residents and distributes about 1.25 million meals a week.<sup>[5, 26]</sup> In 2025 the cancellation of USDA's Local Food Purchase Assistance program cost it $4.2 million, about 2.5 million meals.<sup>[25, 26]</sup></p>
<p class="note">These are Feeding America's modeled food-insecurity estimates, a different measure from the USDA food-desert (low-income, low-access) data used on this site's county pages. See <a href="{base}/faq/#desert-vs-insecurity">food desert vs. food insecurity</a>.</p>
<p>Explore the map data: <a href="{base}/counties/tx/dallas-county/">Dallas County</a> · <a href="{base}/counties/tx/tarrant-county/">Tarrant County</a> · <a href="{base}/states/texas/">all Texas counties</a>.</p>
""",
  "sources": [4, 5, 25, 26],
 },
 {
  "slug": "three-miles-without-a-car",
  "title": "Three miles is not three miles",
  "kicker": "Transportation",
  "dek": "With a car, a store three miles away is a 50-minute errand. Without one, the same trip can approach three hours.",
  "date": "2026-11-29",
  "body": """
<p>Ask why food deserts hurt and the honest one-word answer is transportation. Distance is only a stand-in for the real cost: the time, money and effort it takes to move a week of groceries from a shelf to a kitchen.</p>
<p>For a household with a reliable car, a store three miles away costs about <strong>fifty minutes</strong> round trip including shopping, plus a dollar or two of gas. USDA counts roughly <strong>1.9 million</strong> low-income, low-access U.S. households with no vehicle.<sup>[1]</sup> For them the same trip means walking to a stop, waiting, riding, transferring, waiting again, shopping, then doing it all in reverse while carrying everything. In the report's illustrative model, built on DART-style logistics, the realistic total approaches <strong>three hours</strong>.</p>
<p class="note">The three-hour figure is an illustrative model from the report, not a measured trip.</p>
<h2>What the trip costs beyond the shelf price</h2>
<ul>
<li>Smaller, more frequent trips to closer, costlier stores.</li>
<li>No bulk discounts, because you buy only what two arms can carry.</li>
<li>A bias toward light, shelf-stable, processed food and away from milk, produce and frozen goods.</li>
</ul>
<p>The Dallas County health assessment's community listening sessions describe the same thing: not an absence of food, but an obstacle course between residents and the good kind.<sup>[6]</sup> Dallas Area Rapid Transit's GoLink on-demand zones exist partly because the fixed-route bus map and the grocery map do not line up.<sup>[62]</sup></p>
<p>When Daron Babcock moved into the Bonton neighborhood of South Dallas in 2011–2012, reaching a grocery store meant a three-hour round trip by bus.<sup>[28]</sup> See <a href="{base}/stories/community-built/">what grew from that</a>.</p>
<h2>In the data</h2>
<p>Every county page on this site shows the share of households with no vehicle. <a href="{base}/counties/tx/dallas-county/">Dallas County</a>: 11.2 percent, against 8.7 percent nationally.</p>
""",
  "sources": [1, 6, 28, 62],
 },
 {
  "slug": "grocery-math",
  "title": "$1.70 on every $100: the math behind the map",
  "kicker": "Grocery economics",
  "dek": "Why don't grocers just build stores where they're needed? Because the average U.S. food retailer keeps $1.70 of profit per $100 of sales.",
  "date": "2026-11-29",
  "body": """
<p>According to FMI, The Food Industry Association, the average net profit margin for U.S. food retailers in 2024 was <strong>1.7 percent</strong>.<sup>[8]</sup> Of every $100 that crosses the register, about $98.30 goes to the cost of goods, labor, rent, utilities, refrigeration, spoilage and theft, insurance, security and logistics. What remains, $1.70, is the entire reward and the entire cushion.</p>
<h2>Every pressure lands on the same $1.70</h2>
<ul>
<li>Lower household incomes mean smaller baskets, so fixed costs spread over less revenue.</li>
<li>SNAP-heavy sales cluster at the start of the month, while payroll and refrigeration run all month.</li>
<li>Fresh departments, exactly what a food desert lacks, carry the highest spoilage.</li>
<li>Insurance, security and employee turnover run higher.</li>
</ul>
<p>None of this requires malice to produce a grocery gap. The report's conclusion is that the useful question is not “why won't grocers come?” but “what specific costs and risks must be offset, for how long, with what strings attached, to make a store survive here?”</p>
<h2>Stores alone don't fix diets</h2>
<p>A study in the <cite>Quarterly Journal of Economics</cite> found that equalizing access to stores and products would close only about 10 percent of the nutrition gap between low- and high-income households; roughly 90 percent comes from demand-side factors such as income, prices, time, marketing and nutrition knowledge.<sup>[15]</sup> A separate 2017 study found that the presence of a food swamp, where fast food and convenience stores far outnumber grocers, predicts adult obesity more strongly than the absence of a grocery store.<sup>[16]</sup></p>
<p>Next: <a href="{base}/stories/dallas-openings-and-closings/">what happened when Dallas stores opened and closed, 2022–2026</a>.</p>
""",
  "sources": [8, 15, 16],
 },
 {
  "slug": "dallas-openings-and-closings",
  "title": "Openings and closings: Dallas's fragile grocery map, 2022–2026",
  "kicker": "Dallas · retail",
  "dek": "Two Joe V's opened. Two Save A Lots and West Dallas's only major grocer closed. A subsidized Tom Thumb is still in development.",
  "date": "2026-11-29",
  "body": """
<p>Four years of Dallas grocery news, read together, show how fragile food access is in both directions.</p>
<h2>The openings</h2>
<p>In 2022 H-E-B bought an Albertsons building on West Wheatland Road in South Oak Cliff that had sat vacant for roughly a decade. On June 12, 2024, it opened there as the first Dallas–Fort Worth Joe V's Smart Shop, H-E-B's smaller, limited-assortment discount format. A second Dallas Joe V's followed in 2025 on South Buckner Boulevard, with a third North Texas store announced for Irving.<sup>[9, 10]</sup></p>
<h2>The subsidized opening</h2>
<p>In 2023 the City of Dallas approved more than $5 million in incentives for a roughly 50,000-square-foot Tom Thumb at the RedBird development, the former Red Bird Mall. As of 2026 it remains in development. An earlier city program offering up to $3 million for southern Dallas grocery development attracted zero takers.<sup>[10]</sup></p>
<h2>The closings</h2>
<p>In 2024 two Save A Lot stores in southern Dallas closed, on Lancaster Road and near Fair Park, leaving a Fiesta Mart as the only nearby source of fresh produce for parts of South Dallas.<sup>[11]</sup> In October 2025 Cash Saver on Singleton Boulevard closed, taking with it West Dallas's only major grocery store. The store's general manager told <cite>The Dallas Morning News</cite> the location never reached the sales needed to avoid unsustainable losses, and the District 6 council office said it received no advance notice. Residents were left with a smaller grocer about a mile away and a new Sprouts about a mile and a half out.<sup>[12]</sup></p>
<h2>Three lessons from the report</h2>
<ol>
<li><strong>Openings are events; survival is a condition.</strong> A ribbon-cutting guarantees nothing.</li>
<li><strong>Closures are predictable and unmonitored.</strong> Shrinking hours, empty shelves and deferred maintenance show up long before the last day. The report proposes a low-cost closure early-warning system.</li>
<li><strong>The right format beats the biggest subsidy.</strong> A retailer whose cost structure fit the neighborhood entered on its own math; the city's general $3 million offer found no one.</li>
</ol>
<p class="note">The USDA Food Access Research Atlas behind this site's county pages uses 2019 store data and is no longer updated, so none of these openings or closings appear in it.<sup>[1]</sup></p>
""",
  "sources": [1, 9, 10, 11, 12],
 },
 {
  "slug": "community-built",
  "title": "What grew from inside: Bonton Farms and WE Over Me Farm",
  "kicker": "Dallas · community",
  "dek": "Two nationally known South Dallas models, and why their founders say they are evidence of how badly the surrounding system failed.",
  "date": "2026-11-29",
  "body": """
<h2>Bonton Farms</h2>
<p>When Daron Babcock moved into the Bonton neighborhood of South Dallas in 2011–2012, the nearest grocery store was a three-hour round trip by bus, and rates of diabetes, heart disease, stroke and cancer ran more than 50 percent above the county average. The farm he and neighbors started in 2015 grew into an extension farm, the Market at Bonton Farms and café (2019), workforce development built around returning citizens, and statewide policy wins including the Bonton Farms Act. It received the city's Pegasus Prize in 2016.<sup>[28]</sup></p>
<p><strong>Lesson:</strong> trust is infrastructure. Bonton works because it is of the neighborhood, and it stacks food with jobs, health and dignity rather than selling vegetables alone.</p>
<h2>WE Over Me Farm at Paul Quinn College</h2>
<p>In 2010 Paul Quinn College president Michael Sorrell turned the campus football field into a working organic farm; the campus sat in a food desert with no grocery store for roughly four miles. The farm produces upward of 20,000 pounds of food a year, donates about 15 percent to community partners including the North Texas Food Bank, and counts Legends Hospitality as its largest client. Roughly $600,000 once spent on football was redirected to academics.<sup>[29]</sup></p>
<p><strong>Lesson:</strong> anchor institutions hold convertible assets: land, kitchens and purchasing power. The question for every campus, hospital and congregation with land is the one Sorrell asked: what is this asset for?</p>
<h2>The wider network</h2>
<p>Around them operates a dense ecosystem the report names: Crossroads Community Services<sup>[73]</sup>, Brother Bill's Helping Hand in West Dallas, whose free grocery store became more important when Cash Saver closed<sup>[74, 12]</sup>, Jubilee Park &amp; Community Center<sup>[72]</sup>, For Oak Cliff and Southern Dallas Thrives. The North Texas Food Bank, founded in 1982, now serves a 12-county area with 744,370 food-insecure people.<sup>[27]</sup></p>
<p class="note">Communities should not need a miracle farm to get a tomato. The report presents these as models to learn from, and as a measure of what the surrounding system did not provide.</p>
""",
  "sources": [12, 27, 28, 29, 72, 73, 74],
 },
]

FAQ = [
 ("open-source", "Can I fork this project and reuse the code?",
  "Yes. The code and compiled data are on GitHub under the MIT license. Anyone is welcome to fork the repository, reuse the work, and build on it, with credit, for everyone's benefit. The repository is at <a href=\"{repo_url}\">{repo_url}</a>. The federal source data (USDA, Census, CDC, BLS) is public domain; the compiled county CSV is offered under CC0, with credit requested for the agencies and the project. This is an independent project, not an official government product."),
 ("what-is-a-food-desert", "What is a food desert?",
  "A food desert is a low-income area where residents have limited physical access to affordable, nutritious food, usually because full-service grocery stores are far away. The USDA's Food Access Research Atlas flags census tracts that are both low-income (a poverty rate of 20% or more, or median family income at or below 80% of the area's) and low-access (a significant number of residents living more than a set distance from a supermarket)."),
 ("how-many-americans", "How many Americans live in food deserts?",
  "It depends on the distance standard. Using one mile in urban areas and ten miles in rural areas, about 18.8 million Americans (6.1%) live in low-income, low-access tracts. Using half a mile urban and ten miles rural, it is 53.6 million (17.4%). Both are official USDA measures. About 1.9 million households are low-income, far from a supermarket and have no vehicle."),
 ("desert-vs-insecurity", "What is the difference between a food desert and food insecurity?",
  "A food desert is about place: distance to a grocery store in a low-income area. Food insecurity is about household resources: not having consistent, dependable access to enough food because of limited money. A family can live across the street from a supermarket and be food insecure, or ten miles from a store and be food secure. They overlap because poverty drives both, but they call for different fixes: stores, transportation and planning for deserts; income, benefits and prices for insecurity."),
 ("food-swamp", "What is a food swamp? What is food apartheid?",
  "A food swamp is an area where fast food, convenience stores, dollar stores and gas-station food far outnumber sources of fresh groceries; a 2017 study found food swamps predict adult obesity more strongly than food deserts do. “Food apartheid,” a term popularized by farmer and food-justice leader Karen Washington, argues that “desert” makes the problem sound natural when it was produced by redlining, segregation, highway construction and disinvestment."),
 ("severity-index", "What does the severity score on this site mean?",
  "Each county gets a custom severity index from 0 to 100, built from USDA Food Access Research Atlas (2019) tract indicators. It is not a published USDA county percentage. Counties are grouped into four bands: Low (7–38), Moderate (39–48), High (48–59) and Very high (59–94). Bands are set from the unrounded score, so a county shown at 48 or 59 can sit in either neighboring band. The national average in this dataset is 45."),
 ("county-missing", "Why isn't my county on the site?",
  "The site covers {counties} counties in 50 states and DC that contain at least one food-desert (low-income, low-access) census tract in the USDA Atlas. Counties with no flagged tracts are not listed. Some large urban counties, such as the New York City boroughs, are absent from the source file."),
 ("most-counties", "Which state has the most counties with food deserts?",
  "{top_state_counties}. By people with low food access, the largest totals are in {top_state_people}."),
 ("highest-severity", "Which counties have the highest severity scores?",
  "The highest severity scores in this dataset are {top_counties}. See each state page for a full ranked list."),
 ("dallas-gap", "What is the life-expectancy gap in Dallas?",
  "The Dallas County 2025 Community Health Needs Assessment reports life expectancy of 67.8 years in ZIP 75210 (South Dallas/Fair Park) and 85.0 years in ZIP 75205 (Highland Park), a 17.2-year gap inside one county. The county overall is 77.2 years. Source: Parkland Health and Dallas County Health and Human Services, 2025 CHNA, p. 63."),
 ("how-current", "How current is the data?",
  "Food-desert tracts come from the USDA Food Access Research Atlas, which uses 2019 store data; USDA has discontinued updates. Population is mostly 2023 Census estimates, store counts are 2020 (2016 where 2020 is missing), life expectancy is CDC USALEEP, and weekly grocery figures are modeled from the 2024 BLS Consumer Expenditure Survey. Store openings and closings since 2019 are not reflected."),
 ("who-made-this", "Who made The Food Gap?",
  "The Food Gap is an independent project started by Chris H, a student in Dallas–Fort Worth, growing out of his research report <em>Beyond the Food Desert</em> (June 2026). It is not an official USDA, CDC, Census or BLS product."),
 ("use-the-data", "Can I use or download the data?",
  "Yes. The full county table is available as a CSV on the <a href=\"{base}/data/\">Data and methodology</a> page. The underlying sources are U.S. federal public-domain data; please credit the original agencies and The Food Gap."),
 ("privacy", "Does this site track me?",
  "The site has no accounts, cookies, ads, or personal-data tracking. It uses GoatCounter, a cookie-free counter, for anonymous page-view counts plus counts of outbound-link clicks and file downloads (such as the county CSV). GoatCounter does not collect personal information and is not used for advertising. See the <a href=\"{base}/privacy/\">privacy page</a>."),
]
