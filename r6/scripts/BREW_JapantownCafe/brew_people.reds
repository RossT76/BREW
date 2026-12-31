// BREW - Japantown Cafe: the staff, the customers and the counter shop.
// Two members of staff and six customers. Each person has an invisible helper ("spot") that plays
// one of the game's own animations, for example wiping the counter, eating or checking a phone.
// V can order food and drink from the staff at the till.
// Only IDs are kept between checks, never the people themselves, so nobody is held in memory
// after another save is loaded.

public class BrewPeopleTick extends DelayCallback {
  public let m_system: wref<BrewPeopleSystem>;

  public func Call() -> Void {
    if IsDefined(this.m_system) {
      this.m_system.Tick();
    };
  }
}

public class BrewCounterInput extends IScriptable {
  public let m_system: wref<BrewPeopleSystem>;

  protected cb func OnAction(action: ListenerAction, consumer: ListenerActionConsumer) -> Bool {
    if IsDefined(this.m_system)
    && Equals(ListenerAction.GetType(action), gameinputActionType.BUTTON_PRESSED)
    && this.m_system.OnChoiceInput(ListenerAction.GetName(action)) {
      ListenerActionConsumer.Consume(consumer);
      return true;
    };
    return false;
  }
}

public class BrewPerson extends IScriptable {
  public let record: TweakDBID;
  public let look: CName;
  public let spotFile: ResRef;
  public let pos: Vector4;
  public let yaw: Float;
  public let person: EntityID;
  public let spot: EntityID;
  public let here: Float;    // how long both have been loaded
  public let wait: Float;    // time until the animation may be started again
  public let tries: Int32;
  public let setUp: Bool;
  public let started: Bool;
  public let missed: Bool;
  public let moves: Int32;   // how often they were moved before this start
  public let offTime: Float; // how long they have been out of place
  public let fixes: Int32;
}

public class BrewPeopleSystem extends ScriptableSystem {
  private let m_people: array<ref<BrewPerson>>;
  private let m_running: Bool;
  private let m_spawned: Bool;
  private let m_atCounter: Bool;
  private let m_promptVisible: Bool;
  private let m_promptSince: Float;
  private let m_input: ref<BrewCounterInput>;
  private let m_widget: wref<dialogWidgetGameController>;

  public static func Get(gi: GameInstance) -> ref<BrewPeopleSystem> {
    return GameInstance.GetScriptableSystemsContainer(gi).Get(n"BrewPeopleSystem") as BrewPeopleSystem;
  }

  // The first person on the list is the one who serves at the till.
  private func FillList() -> Void {
    ArrayClear(this.m_people);
    this.Add(t"Character.BREW_Server", n"brew_server", r"brew\\npc\\ws_glass.ent", -557.831, 938.258, 20.040, 145.0); // server
    this.Add(t"Character.BREW_Barista", n"brew_barista", r"brew\\npc\\ws_rag.ent", -556.301, 936.868, 20.040, 145.0); // barista
    this.Add(t"Character.BREW_Guest_Man", n"service__vendor_ma__wat_kab_clothingshop_01", r"brew\\npc\\ws_wait.ent", -560.516, 937.735, 19.960, -35.0); // browse
    this.Add(t"Character.BREW_Guest_Woman", n"service__vendor_wa__cct_cpz_food_01", r"brew\\npc\\ws_phone_stand.ent", -556.529, 935.061, 19.960, -35.0); // pickup
    this.Add(t"Character.BREW_Guest_Man", n"service__vendor_ma__mq023__street_vendor_karim", r"brew\\npc\\ws_burger.ent", -563.370, 930.933, 19.960, -179.7); // eat
    this.Add(t"Character.BREW_Guest_Woman", n"service__vendor_wa__std_rcr_clothingshop_01", r"brew\\npc\\ws_lean.ent", -563.438, 929.375, 19.960, -5.3); // chat
    this.Add(t"Character.BREW_Guest_Woman", n"service__vendor_wa__wat_nid_clothingshop_01", r"brew\\npc\\ws_phone_sit.ent", -561.473, 929.181, 19.960, -103.6); // phone
    this.Add(t"Character.BREW_Guest_Woman", n"service__vendor_wa__cct_cpz_medic_01", r"brew\\npc\\ws_tablet.ent", -562.549, 927.584, 19.960, 149.0); // tablet
  }

  private func Add(record: TweakDBID, look: CName, spotFile: ResRef, x: Float, y: Float, z: Float, yaw: Float) -> Void {
    let p = new BrewPerson();
    p.record = record;
    p.look = look;
    p.spotFile = spotFile;
    p.pos = new Vector4(x, y, z, 1.0);
    p.yaw = yaw;
    ArrayPush(this.m_people, p);
  }

  private func OnPlayerAttach(request: ref<PlayerAttachRequest>) -> Void {
    this.m_atCounter = false;
    this.m_promptVisible = false;
    this.m_input = null;
    if !this.m_running {
      this.m_running = true;
      this.NextTick();
    };
  }

  private func OnDetach() -> Void {
    this.m_running = false;
    this.m_atCounter = false;
  }

  private func NextTick() -> Void {
    let tick = new BrewPeopleTick();
    tick.m_system = this;
    GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(tick, 0.50);
  }

  private func Now() -> Float {
    return EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
  }

  private func Player() -> wref<PlayerPuppet> {
    return GameInstance.GetPlayerSystem(this.GetGameInstance()).GetLocalPlayerMainGameObject() as PlayerPuppet;
  }

  public func Tick() -> Void {
    if !this.m_running {
      return;
    };
    let player = this.Player();
    let entities = GameInstance.GetDynamicEntitySystem();
    if IsDefined(player) && IsDefined(entities) && entities.IsReady() {
      if !this.m_spawned {
        this.SpawnAll(entities);
      } else {
        for p in this.m_people {
          this.UpdatePerson(p);
        };
      };
      let near = this.IsPlayerAtCounter(player);
      if NotEquals(near, this.m_atCounter) {
        this.SetAtCounter(near);
      };
    };
    this.NextTick();
  }

  // ---- people

  private func SpawnAll(entities: ref<DynamicEntitySystem>) -> Void {
    this.m_spawned = true;
    entities.DeleteTagged(n"BrewStaff");
    entities.DeleteTagged(n"BrewStaffSpots");
    this.FillList();
    for p in this.m_people {
      if IsDefined(TweakDBInterface.GetCharacterRecord(p.record)) {
        p.spot = this.Create(entities, p, false);
        p.person = this.Create(entities, p, true);
      };
    };
  }

  private func Create(entities: ref<DynamicEntitySystem>, p: ref<BrewPerson>, isPerson: Bool) -> EntityID {
    let angles: EulerAngles;
    angles.Yaw = p.yaw;
    let spec = new DynamicEntitySpec();
    if isPerson {
      spec.recordID = p.record;
      spec.appearanceName = p.look;
      spec.tags = [n"BrewStaff"];
    } else {
      spec.templatePath = p.spotFile;
      spec.tags = [n"BrewStaffSpots"];
    };
    spec.position = p.pos;
    spec.orientation = EulerAngles.ToQuat(angles);
    spec.persistState = false;
    spec.persistSpawn = false;
    spec.alwaysSpawned = false;
    return entities.CreateEntity(spec);
  }

  private func Find(id: EntityID) -> wref<GameObject> {
    if !EntityID.IsDefined(id) {
      return null;
    };
    return GameInstance.FindEntityByID(this.GetGameInstance(), id) as GameObject;
  }

  private func UpdatePerson(p: ref<BrewPerson>) -> Void {
    let gi = this.GetGameInstance();
    let puppet = this.Find(p.person) as ScriptedPuppet;
    let spot = this.Find(p.spot);
    // Playing an animation on somebody who isn't fully loaded can crash the game.
    if !IsDefined(puppet) || !IsDefined(spot) || !puppet.IsAttached() || !spot.IsAttached()
    || puppet.IsDead() || !IsDefined(puppet.GetAIControllerComponent()) {
      p.here = 0.0;
      p.wait = 0.0;
      p.tries = 0;
      p.setUp = false;
      p.started = false;
      p.missed = false;
      p.moves = 0;
      p.offTime = 0.0;
      p.fixes = 0;
      return;
    };
    p.here += 0.50;
    if !p.setUp {
      p.setUp = true;
      let agent = puppet.GetAttitudeAgent();
      if IsDefined(agent) {
        agent.SetAttitudeGroup(n"friendly");
      };
      StatusEffectHelper.ApplyStatusEffect(puppet, t"BaseStatusEffect.Invulnerable");
    };
    if p.here < 1.00 {
      return;
    };
    let workspots = GameInstance.GetWorkspotSystem(gi);
    let offset = Vector4.Distance(puppet.GetWorldPosition(), p.pos);
    if workspots.IsActorInWorkspot(puppet) {
      p.tries = 0;
      p.missed = false;
      p.wait = 0.0;
      // Somebody who is out of place is taken out of the animation, then put back below.
      if offset > 0.40 && p.fixes < 10 {
        p.offTime += 0.50;
        if p.offTime >= 2.0 {
          p.offTime = 0.0;
          p.fixes += 1;
          workspots.SendFastExitSignal(puppet, new Vector3(0.0, 0.0, 0.0), false, false, true);
        };
      } else {
        p.offTime = 0.0;
      };
      return;
    };
    p.offTime = 0.0;
    p.wait -= 0.50;
    if p.wait > 0.0 {
      return;
    };
    // The game can say "no" for a moment between two moves, so look twice before starting again.
    if p.tries == 0 && p.started && !p.missed {
      p.missed = true;
      return;
    };
    // Moving somebody takes effect a moment later, so the animation waits for the next check.
    if offset > 0.10 && p.moves < 3 {
      let angles: EulerAngles;
      angles.Yaw = p.yaw;
      p.moves += 1;
      GameInstance.GetTeleportationFacility(gi).Teleport(puppet, p.pos, angles);
      return;
    };
    workspots.PlayInDeviceSimple(spot, puppet, false, n"workspot", n"", n"", 0.0, WorkspotSlidingBehaviour.PlayAtResourcePosition);
    p.moves = 0;
    p.started = true;
    p.missed = false;
    p.tries += 1;
    p.wait = 6.0;
    if p.tries >= 5 {
      p.tries = 0;
      p.wait = 60.0;
    };
  }

  // ---- ordering at the till

  private func Server() -> wref<ScriptedPuppet> {
    if ArraySize(this.m_people) == 0 {
      return null;
    };
    return this.Find(this.m_people[0].person) as ScriptedPuppet;
  }

  private func IsPlayerAtCounter(player: wref<PlayerPuppet>) -> Bool {
    let till = new Vector4(-558.330, 937.545, 21.10, 1.0);
    let eyes = player.GetWorldPosition();
    eyes.Z += 1.60;
    if Vector4.Distance(eyes, till) > 2.60 || player.IsInCombat() {
      return false;
    };
    let forward = Vector4.Normalize(GameInstance.GetCameraSystem(this.GetGameInstance()).GetActiveCameraForward());
    if Vector4.Dot(forward, Vector4.Normalize(till - eyes)) < 0.50 {
      return false;
    };
    let server = this.Server();
    return IsDefined(server) && server.IsAttached();
  }

  private func SetAtCounter(near: Bool) -> Void {
    let player = this.Player();
    this.m_atCounter = near;
    if near {
      if !IsDefined(this.m_input) {
        this.m_input = new BrewCounterInput();
        this.m_input.m_system = this;
        player.RegisterInputListener(this.m_input, n"ChoiceApply");
      };
    } else {
      if IsDefined(this.m_input) {
        player.UnregisterInputListener(this.m_input, n"ChoiceApply");
        this.m_input = null;
      };
    };
    this.RefreshPrompt();
  }

  private func RefreshPrompt() -> Void {
    let board = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UIInteractions);
    if !IsDefined(board) {
      return;
    };
    let value = board.GetVariant(GetAllBlackboardDefs().UIInteractions.DialogChoiceHubs);
    if IsDefined(this.m_widget) {
      this.m_widget.BrewCounterRefresh(value);
    } else {
      board.SetVariant(GetAllBlackboardDefs().UIInteractions.DialogChoiceHubs, value, true);
    };
  }

  // Adds the "Order" choice, but never on top of somebody else's choices.
  public func AddPrompt(widget: ref<dialogWidgetGameController>, value: Variant) -> Variant {
    this.m_widget = widget;
    let data: DialogChoiceHubs = FromVariant<DialogChoiceHubs>(value);
    let i = ArraySize(data.choiceHubs) - 1;
    while i >= 0 {
      if data.choiceHubs[i].id == 88420200 {
        ArrayErase(data.choiceHubs, i);
      };
      i -= 1;
    };
    let wasVisible = this.m_promptVisible;
    this.m_promptVisible = this.m_atCounter && ArraySize(data.choiceHubs) == 0;
    if !this.m_promptVisible {
      return ToVariant(data);
    };
    if !wasVisible {
      this.m_promptSince = this.Now();
    };
    let hub: ListChoiceHubData;
    hub.id = 88420200;
    hub.title = "BREW";
    hub.activityState = EVisualizerActivityState.Active;
    let choice: ListChoiceData;
    choice.localizedName = "Order food and drink";
    choice.inputActionName = n"None";
    choice.type.SetType(gameinteractionsChoiceType.QuestImportant);
    ArrayPush(hub.choices, choice);
    ArrayPush(data.choiceHubs, hub);
    return ToVariant(data);
  }

  public func IsPromptVisible() -> Bool {
    return this.m_promptVisible;
  }

  public func OnChoiceInput(action: CName) -> Bool {
    if !this.m_promptVisible || !this.m_atCounter || NotEquals(action, n"ChoiceApply") {
      return false;
    };
    if this.Now() - this.m_promptSince < 0.20 {
      return true;
    };
    this.SetAtCounter(false);
    this.OpenShop();
    return true;
  }

  private func OpenShop() -> Void {
    let server = this.Server();
    if !IsDefined(server) || !IsDefined(TweakDBInterface.GetVendorRecord(t"Vendors.BREW_Counter")) {
      return;
    };
    if !IsDefined(server.brewShop) {
      server.brewShop = new Vendor();
      server.brewShop.Initialize(this.GetGameInstance(), t"Vendors.BREW_Counter", server);
      server.brewShop.OnAttach(server);
    };
    server.brewShop.BrewFillMenu();
    let panel = new VendorPanelData();
    panel.data.vendorId = "Vendors.BREW_Counter";
    panel.data.entityID = server.GetEntityID();
    panel.data.isActive = true;
    GameInstance.GetUISystem(this.GetGameInstance()).RequestVendorMenu(panel);
  }
}

// ---- the shop itself
// It lives on the server for as long as he is loaded. It is never added to the game's saved list of shops.

@addField(ScriptedPuppet)
public let brewShop: ref<Vendor>;

@wrapMethod(MarketSystem)
public final static func GetVendorID(vendor: wref<GameObject>) -> TweakDBID {
  let puppet = vendor as ScriptedPuppet;
  if IsDefined(puppet) && IsDefined(puppet.brewShop) {
    return puppet.brewShop.GetVendorTweakID();
  };
  return wrappedMethod(vendor);
}

@wrapMethod(MarketSystem)
private final func GetOrAddVendor(vendorObject: ref<GameObject>) -> ref<Vendor> {
  let puppet = vendorObject as ScriptedPuppet;
  if IsDefined(puppet) && IsDefined(puppet.brewShop) {
    return puppet.brewShop;
  };
  return wrappedMethod(vendorObject);
}

@addMethod(Vendor)
private final func BrewOffer(id: TweakDBID) -> Void {
  let row: SItemStack;
  if !IsDefined(TweakDBInterface.GetItemRecord(id)) {
    return;
  };
  row.itemID = ItemID.FromTDBID(id);
  row.quantity = 20;
  row.dynamicTags = RPGManager.GetItemRecord(row.itemID).Tags();
  row.isAvailable = true;
  ArrayPush(this.m_stock, row);
}

@addMethod(Vendor)
public final func BrewFillMenu() -> Void {
  ArrayClear(this.m_stock);
  this.BrewOffer(t"Items.BREW_Coffee");
  this.BrewOffer(t"Items.BREW_Tea");
  this.BrewOffer(t"Items.BREW_Water");
  this.BrewOffer(t"Items.BREW_Sandwich");
  this.BrewOffer(t"Items.BREW_Pastry");
  this.BrewOffer(t"Items.BREW_NoodlePot");
  this.m_lastInteractionTime = GameInstance.GetTimeSystem(this.m_gameInstance).GetGameTimeStamp();
  this.m_stockInit = true;
  this.m_inventoryInit = false;
}

@addMethod(dialogWidgetGameController)
public func BrewCounterRefresh(value: Variant) -> Void {
  this.OnDialogsData(value);
}

@addMethod(dialogWidgetGameController)
public func BrewCounterFocus() -> Void {
  this.OnDialogsActivateHub(88420200);
  this.OnDialogsSelectIndex(0);
}

@wrapMethod(InteractionUIBase)
protected cb func OnDialogsData(value: Variant) -> Bool {
  let widget = this as dialogWidgetGameController;
  if !IsDefined(widget) {
    return wrappedMethod(value);
  };
  let player = this.GetPlayerControlledObject();
  if !IsDefined(player) {
    return wrappedMethod(value);
  };
  let people = BrewPeopleSystem.Get(player.GetGame());
  if !IsDefined(people) {
    return wrappedMethod(value);
  };
  let result = wrappedMethod(people.AddPrompt(widget, value));
  if people.IsPromptVisible() {
    widget.BrewCounterFocus();
  };
  return result;
}
