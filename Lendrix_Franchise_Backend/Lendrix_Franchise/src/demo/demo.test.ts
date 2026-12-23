import assert from 'node:assert/strict';
import { apiRequest, authorizeRoute, fetchAuthAccounts, fetchDashboardState, initiateLogin, verifyMfa } from '../api/client';
import { ROLE_NAVIGATION_CONFIG } from '../shared/navigation';

// Any accidental network dependency must fail this static-hosting regression check.
globalThis.fetch = async () => { throw new Error('Demo must not make network requests'); };

const accounts = await fetchAuthAccounts();
assert.equal(new Set(accounts.map(account => account.role)).size, 4);
for (const account of accounts) {
  const challenge = await initiateLogin(account.id);
  await assert.rejects(verifyMfa(challenge.challengeId, 'invalid'));
  const session = await verifyMfa(challenge.challengeId, challenge.builtInChallengeCode);
  await assert.rejects(verifyMfa(challenge.challengeId, challenge.builtInChallengeCode));
  const dashboard = await fetchDashboardState(session.token);
  assert.equal(dashboard.user.id, account.id);
  assert.equal((await authorizeRoute(session.token, ROLE_NAVIGATION_CONFIG[account.role].basePath)).authorized, true);
  const otherPath = account.role === 'COMPANY' ? '/franchisee/overview' : '/company/overview';
  await assert.rejects(authorizeRoute(session.token, otherPath));
  if (account.role === 'FRANCHISEE') {
    await apiRequest(session.token, '/api/customers', {
      method: 'POST', body: JSON.stringify({ name: 'Static Demo Customer', city: 'Pune' }),
    });
    const updated = await fetchDashboardState(session.token);
    assert.ok(updated.customers.some(customer => customer.name === 'Static Demo Customer'));
  }
  await apiRequest(session.token, '/api/auth/logout', { method: 'POST' });
  await assert.rejects(fetchDashboardState(session.token));
}
console.log(`Passed: ${accounts.length} accounts, all roles, MFA, routing, customer creation, logout, zero network calls.`);
