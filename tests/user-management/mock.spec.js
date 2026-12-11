const { test, expect } = require('@playwright/test');
const base = 'http://127.0.0.1:3000';
const admin = 'http://127.0.0.1:3001';
const generalMockUrl = base + '/client/mock.html';
const adminMockUrl = admin + '/';
test('general user registration, validation, settings and logout', async ({page}) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(generalMockUrl);
  await page.getByRole('button',{name:'新規登録',exact:true}).click();
  await page.locator('[name=email]').fill('new@example.com');
  await page.locator('[name=name]').fill('   ');
  await page.locator('[name=password]').fill('example');
  await page.locator('[name=confirm]').fill('example');
  await page.getByRole('button',{name:'登録（仮）'}).click();
  await expect(page.getByRole('status')).toContainText('表示名を入力');
  await page.locator('[name=email]').fill('new@example.com');
  await page.locator('[name=name]').fill('New User');
  await page.locator('[name=password]').fill('example');
  await page.locator('[name=confirm]').fill('example');
  await page.getByRole('button',{name:'登録（仮）'}).click();
  await expect(page.getByRole('heading')).toContainText('New User');
  await page.getByRole('button',{name:'アカウント設定'}).click();
  await page.locator('[name=name]').fill('Updated User');
  await page.getByRole('button',{name:'変更を保存（仮）'}).click();
  await expect(page.getByRole('heading')).toContainText('Updated User');
  await page.getByRole('button',{name:'ログアウト'}).click();
  await page.getByRole('button',{name:'ログイン',exact:true}).click();
  await page.locator('[name=email]').fill('new@example.com');
  await page.locator('[name=password]').fill('example');
  await page.getByRole('button',{name:'ログイン（仮）'}).click();
  await expect(page.getByRole('heading')).toContainText('Updated User');
  expect(errors).toEqual([]);
});
test('admin search, registration, edit, suspension and logout', async ({page}) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(adminMockUrl);
  await page.locator('#admin-id').fill('admin');
  await page.locator('#admin-password').fill('example');
  await page.getByRole('button',{name:'ログイン（仮）'}).click();
  await page.locator('#search').fill('test02');
  await expect(page.locator('[data-user]')).toHaveCount(1);
  await page.locator('[data-user]').click();
  await expect(page.getByRole('heading')).toHaveText('一般ユーザー詳細');
  await page.getByRole('button',{name:'編集する'}).click();
  await page.locator('#name').fill('Updated');
  await page.getByRole('button',{name:'変更を保存'}).click();
  await expect(page.locator('dd').nth(1)).toHaveText('Updated');
  await page.getByRole('button',{name:'編集する'}).click();
  await page.locator('#toggle').click();
  await expect(page.locator('#toggle')).toHaveText('利用停止を解除する');
  await page.locator('#toggle').click();
  await expect(page.locator('#toggle')).toHaveText('利用停止にする');
  await page.locator('nav [data-view=new]').click();
  await page.locator('#email').fill('new@example.com');
  await page.locator('#name').fill('New User');
  await page.locator('#password').fill('example');
  await page.locator('#confirm').fill('example');
  await page.getByRole('button',{name:'登録する'}).click();
  await expect(page.locator('dd')).toContainText(['U0004','New User','new@example.com','有効']);
  await page.locator('#mock-logout').click();
  await expect(page.getByRole('heading')).toHaveText('管理者ログイン（モック）');
  expect(errors).toEqual([]);
});

test('general user invalid registration and test login', async ({page}) => {
  await page.goto(generalMockUrl);
  await page.getByRole('button',{name:'ログイン',exact:true}).click();
  await page.getByRole('button',{name:'テストユーザーでログイン'}).click();
  await expect(page.getByRole('heading')).toContainText('テストユーザー');
  await page.getByRole('button',{name:'ログアウト'}).click();
  await page.getByRole('button',{name:'新規登録',exact:true}).click();
  for (const [email,confirm,message] of [['test@example.com','example','重複'],['new@example.com','different','一致しません']]) {
    await page.locator('[name=email]').fill(email);
    await page.locator('[name=name]').fill('Example');
    await page.locator('[name=password]').fill('example');
    await page.locator('[name=confirm]').fill(confirm);
    await page.getByRole('button',{name:'登録（仮）'}).click();
    await expect(page.getByRole('status')).toContainText(message);
  }
});
test('admin invalid registration and reset on reload', async ({page}) => {
  await page.goto(adminMockUrl);
  await page.locator('#admin-id').fill('admin');
  await page.locator('#admin-password').fill('example');
  await page.getByRole('button',{name:'ログイン（仮）'}).click();
  await page.locator('nav [data-view=new]').click();
  for (const [email,confirm,message] of [['test01@example.com','example','重複'],['new@example.com','different','確認欄']]) {
    await page.locator('#email').fill(email);
    await page.locator('#name').fill('Example');
    await page.locator('#password').fill('example');
    await page.locator('#confirm').fill(confirm);
    await page.getByRole('button',{name:'登録する'}).click();
    await expect(page.getByRole('status')).toContainText(message);
  }
  await page.reload();
  await expect(page.getByRole('heading')).toHaveText('管理者ログイン（モック）');
});

test('admin navigation visibility follows login state', async ({page}) => {
  await page.goto(adminMockUrl);
  await expect(page.locator('nav')).toBeHidden();
  await page.locator('#admin-id').fill('admin');
  await page.locator('#admin-password').fill('example');
  await page.getByRole('button',{name:'ログイン（仮）'}).click();
  await expect(page.locator('nav')).toBeVisible();
  await page.locator('#mock-logout').click();
  await expect(page.locator('nav')).toBeHidden();
});

test('independent servers expose only intended resources', async ({request}) => {
  const privateRoutes = [
    '/docs/overview/roadmap.md', '/.git/config', '/src/user/server/server.js',
    '/src/admin/server/server.js', '/src/shared/README.md', '/src/admin/README.md',
    '/server/server.js', '/server/package-lock.json', '/deploy/deploy.sh',
    '/src/admin/public/app.js', '/src/demo/public/index.html', '/admin-server/server.js'
  ];
  for (const route of privateRoutes) {
    expect((await request.get(base + route)).status()).toBe(404);
    expect((await request.get(admin + route)).status()).toBe(503);
  }
  expect((await request.post(admin + '/api/users', {data:{}})).status()).toBe(503);
  expect((await request.get(admin + '/')).status()).toBe(200);
  expect((await request.get(base + '/')).status()).toBe(200);
  expect((await request.get(base + '/api/health')).status()).toBe(200);
  expect((await request.get(admin + '/api/health')).status()).toBe(200);
  expect((await request.get(base + '/apps/bird-shoot/')).status()).toBe(200);
  expect((await request.get(base + '/apps/drawing/')).status()).toBe(200);
  expect((await request.get(base + '/client/mock.html')).status()).toBe(200);
  expect((await request.get(base + '/js/user-mock.js')).status()).toBe(200);
  expect((await request.get(admin + '/app.js')).status()).toBe(200);
  expect((await request.get(admin + '/styles.css')).status()).toBe(200);
  expect((await request.get(base + '/app.js')).status()).toBe(404);
  expect((await request.get(base + '/styles.css')).status()).toBe(404);
  expect((await request.get(base + '/demo-portal/index.html')).status()).toBe(404);
  expect((await request.get(admin + '/client/mock.html')).status()).toBe(503);
  expect((await request.get(admin + '/js/user-mock.js')).status()).toBe(503);
  expect((await request.get(admin + '/apps/bird-shoot/')).status()).toBe(503);
});

test('general JSON API accepts valid requests and rejects invalid JSON', async ({request}) => {
  const response = await request.post(base + '/api/hello', {data: {name: 'Regression'}});
  expect(response.status()).toBe(200);
  expect(await response.json()).toEqual({message: 'Hello, Regression'});
  const invalid = await request.post(base + '/api/hello', {
    headers: {'Content-Type': 'application/json'},
    data: '{"name":'
  });
  expect(invalid.status()).toBe(400);
  expect((await request.get(base + '/api/health')).status()).toBe(200);
});
