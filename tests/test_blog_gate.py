"""Release boundary regressions: reject changed aa-blog outputs, ignore videos."""
import copy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import aa_blog_gate as gate


class OwnedGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=ROOT/'approved-content-baseline/aa-blog'
        cls.approved=gate.read(cls.base/'manifest.json')
        cls.feed=gate.read(cls.base/'feed.json')
        cls.functions=gate.read(cls.base/'functions.json')
        cls.reports={z:gate.read(ROOT/'approved-content-baseline/render-inputs'/(z+'-report.json')) for z in ('93536','90004')}

    def candidate(self):
        return {'browser':copy.deepcopy(self.approved['layout']),'actualAgentEmbed':True,
                'files':{n:r['sha256'] for n,r in self.approved['outputs'].items()},
                'normalizedEmbedSha256':self.approved['normalizedEmbedSha256']}

    def test_existing_approved_pages_layout_feed_and_functions_pass(self):
        gate.compare_owned_outputs(self.approved,self.candidate())
        gate.validate_feed(self.feed,self.reports)
        gate.validate_functions(self.functions)

    def test_all_owned_output_differences_block(self):
        for name in gate.OUTPUT_FILES:
            with self.subTest(name=name):
                current=self.candidate()
                if name=='9-blog-embed.html':current['normalizedEmbedSha256']='0'*64
                else:current['files'][name]='0'*64
                with self.assertRaisesRegex(ValueError,'CS14'):gate.compare_owned_outputs(self.approved,current)

    def test_missing_approval_or_owned_evidence_blocks(self):
        for field,value in [('schemaVersion',0),('scope',['pages']),('approvalStatus','pending'),('approval',{}),('outputs',{})]:
            approved=copy.deepcopy(self.approved);approved[field]=value
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'CS14'):gate.validate_approval(approved)
        for name in gate.OUTPUT_FILES:
            current=self.candidate();del current['files'][name]
            with self.subTest(missing=name),self.assertRaisesRegex(ValueError,'CS13'):gate.compare_owned_outputs(self.approved,current)
        with tempfile.TemporaryDirectory() as d,self.assertRaisesRegex(ValueError,'baseline missing'):gate.verify_baseline(d)

    def test_layout_images_scroll_cta_and_real_embed_checks_stay_strict(self):
        mutations=[('whiteCards',2),('boxedSections',1),('grayBackground',False),('overflow',True),('brokenImages',True),('imageCount',0),('headerScrollsAway',False),('signupStaysAtTop',False),('signupStartsBelowHeader',False),('customerText','Redfin'),('customerText','Get next month’s report'),('headlines',['Invented headline'])]
        for key,value in mutations:
            current=self.candidate();current['browser'][0][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):gate.compare_owned_outputs(self.approved,current)
        for key in ('actualAgentEmbed','embedHeaderAbsent','signupInsideCard','signupMatchesCardWidth','signupStaysAtCardTop'):
            current=self.candidate();next(r for r in current['browser'] if r['file']=='9-blog-embed.html')[key]=False
            with self.subTest(embed=key),self.assertRaises(ValueError):gate.compare_owned_outputs(self.approved,current)
        current=self.candidate();current['browser'].pop()
        with self.assertRaises(ValueError):gate.compare_owned_outputs(self.approved,current)
        current=self.candidate();current['browser'][0]['customerText']+=' Unapproved text'
        with self.assertRaisesRegex(ValueError,'CS14'):gate.compare_owned_outputs(self.approved,current)

    def test_feed_wrong_chart_fact_date_and_invented_metrics_fail(self):
        for key,value in [('title',self.reports['93536']['title'].replace('14.3%','99%')),('summary','Invented summary'),('date','2026-12-06'),('slideImages',['https://review.invalid/media/93536-page-08-chart.png'])]:
            feed=copy.deepcopy(self.feed);feed['catalog']['body']['markets'][0]['posts'][0][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):gate.validate_feed(feed,self.reports)
        for metrics in ({},{'medianPrice':0},{k:0 for k in self.feed['report'][0]['body']['posts'][0]['metrics']}):
            feed=copy.deepcopy(self.feed);feed['report'][0]['body']['posts'][0]['metrics']=metrics
            with self.subTest(metrics=metrics),self.assertRaises(ValueError):gate.validate_feed(feed,self.reports)
        feed=copy.deepcopy(self.feed);feed['catalog']['body']['markets'][0]['zip']='1431'
        with self.assertRaises(ValueError):gate.validate_feed(feed,self.reports)

    def test_function_privacy_ownership_and_failure_contracts_fail_closed(self):
        changes=[('status',500),('headers',{'cache-control':'public','access-control-allow-origin':'*'})]
        for key,value in changes:
            functions=copy.deepcopy(self.functions);functions['zip'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):gate.validate_functions(functions)
        for key,value in [('email','private@example.invalid'),('license','private'),('stripe_customer_id','private')]:
            functions=copy.deepcopy(self.functions);functions['zip']['body']['agents'][0][key]=value
            with self.subTest(private=key),self.assertRaises(ValueError):gate.validate_functions(functions)
        functions=copy.deepcopy(self.functions);zips=functions['priority']['body']['zips'];zips['93536']=zips['90004']
        with self.assertRaises(ValueError):gate.validate_functions(functions)
        functions=copy.deepcopy(self.functions);functions['none']['body']=functions['zip']['body']
        with self.assertRaises(ValueError):gate.validate_functions(functions)

    def test_only_owned_sources_participate_no_sibling_or_media_requirement(self):
        with tempfile.TemporaryDirectory() as d:
            parent=Path(d);repo=parent/'aa-blog';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
            (repo/'.gitignore').write_text('node_modules/\n')
            for name in ('src/pages/report.astro','public/embed/app.js','netlify/functions/seat-agents.mjs','scripts/content-gate/check.mjs'):
                p=repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('approved')
            baseline=gate.source_fingerprints(repo)
            sibling=parent/'aa-video-pipeline';sibling.mkdir();(sibling/'dirty.txt').write_text('uncommitted unrelated video change')
            (repo/'public/short.mp4').write_bytes(b'not a video')
            self.assertEqual(gate.source_fingerprints(repo),baseline)
            for name in baseline:
                p=repo/name;p.write_text('changed');self.assertNotEqual(gate.source_fingerprints(repo),baseline);p.write_text('approved')
            self.assertEqual(gate.source_fingerprints(repo),baseline)

    def test_release_requires_own_clean_pushed_source_only(self):
        with tempfile.TemporaryDirectory() as d:
            repo=Path(d).resolve()
            for replies in (['dirty'],['','candidate','main','other refs/heads/main']):
                with patch.object(gate.subprocess,'check_output',side_effect=replies),patch.object(gate,'verify_baseline') as verify:
                    with self.assertRaisesRegex(ValueError,'CS13'):gate.predeploy(repo)
                    verify.assert_not_called()
            with patch.object(gate.subprocess,'check_output',side_effect=['','candidate','main','candidate refs/heads/main']) as git,patch.object(gate,'verify_baseline',return_value='pass') as verify:
                self.assertEqual(gate.predeploy(repo),'pass');verify.assert_called_once()
                self.assertTrue(all(c.kwargs['cwd']==repo for c in git.call_args_list))

    def test_retained_fact_and_html_checks_reject_changed_numbers(self):
        sys.path.insert(0,str(ROOT/'scripts/content-gate/validators'))
        from natural_narration import assert_report
        from content_structure import html_body
        report=copy.deepcopy(self.reports['93536'])
        assert_report(report)
        report['contentFacts']['homes_sold']['current']='999'
        with self.assertRaises(ValueError):assert_report(report)
        original=(ROOT/'approved-content-baseline/5-blog-agent.html').read_text()
        html_body(original,self.reports['93536'],'blog')
        altered=original.replace('$520K','$999K');self.assertNotEqual(original,altered)
        with self.assertRaises(ValueError):html_body(altered,self.reports['93536'],'blog')


if __name__=='__main__':unittest.main()
