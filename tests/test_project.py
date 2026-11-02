import unittest
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from src.rsa_utils import (is_probable_prime, generate_prime, generate_rsa_parameters,
                           generate_structured_message, encrypt)
from src.mitm_attack import mitm_attack
from src.demo import trial

class ProjectTests(unittest.TestCase):
    def test_primes(self):
        for n in (2, 3, 97, 104729):
            self.assertTrue(is_probable_prime(n))
        for n in (-1, 0, 1, 4, 561, 1105, 3215031751):
            self.assertFalse(is_probable_prime(n))

    def test_rsa(self):
        k = generate_rsa_parameters()
        self.assertNotEqual(k['p'], k['q'])
        self.assertEqual(k['p'].bit_length(), 30)
        self.assertEqual(k['q'].bit_length(), 30)
        self.assertEqual(k['n'], k['p'] * k['q'])
        self.assertEqual(math.gcd(k['e'], (k['p'] - 1) * (k['q'] - 1)), 1)
        for m in (0, 1, k['p'], 180, k['n']-1):
            self.assertEqual(pow(encrypt(m,k['e'],k['n']),k['d'],k['n']),m)

    def test_fixed_and_alternative_factors(self):
        n,e = 61*53,17
        r = mitm_attack(n,e,pow(180,e,n),20,20)
        self.assertIn((12,15,180),r.candidates)
        self.assertIn((10,18,180),r.candidates)
        self.assertTrue(all(x[2] == 180 for x in r.candidates))

    def test_no_solution(self):
        self.assertEqual(mitm_attack(3233,17,pow(997,17,3233),20,20).candidates,[])

    def test_noninvertible(self):
        r = mitm_attack(15,3,pow(2,3,15),5,5)
        self.assertEqual(r.skipped_noninvertible,2)
        self.assertIn((2,1,2),r.candidates)

    def test_table_collision_preserves_all_factors(self):
        result = mitm_attack(15, 2, 1, 4, 1)
        self.assertIn((1, 1, 1), result.candidates)
        self.assertIn((4, 1, 4), result.candidates)

    def test_invalid(self):
        for args in ((1,3,0,1,1),(15,0,1,1,1),(15,3,-1,1,1),
                     (15,3,15,1,1),(15,3,1,0,1),(15,3,1,1,-1)):
            with self.assertRaises(ValueError): mitm_attack(*args)
        with self.assertRaises(ValueError): generate_rsa_parameters(29)
        with self.assertRaises(ValueError): generate_prime(2)
        with self.assertRaises(ValueError): is_probable_prime(17, 0)
        for message in (-1, 15):
            with self.assertRaises(ValueError): encrypt(message, 3, 15)
        for a, b in ((1, 2), (2, 1), (3, 5)):
            with self.assertRaises(ValueError): generate_structured_message(15, a, b)

    def test_random_instances(self):
        for _ in range(10):
            row,result,_ = trial(30,100,100)
            self.assertTrue(row['original_message_recovered'])
            self.assertEqual(row['unique_candidate_count'],
                             len({candidate[2] for candidate in result.candidates}))

    def test_invalid_experiment_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'trials.csv'
            output.write_text('existing results\n')
            process = subprocess.run(
                [sys.executable, '-m', 'src.experiments', '--prime-bits', '29',
                 '--output', str(output)], capture_output=True, text=True)
            self.assertNotEqual(process.returncode, 0)
            self.assertEqual(output.read_text(), 'existing results\n')

if __name__ == '__main__': unittest.main()
